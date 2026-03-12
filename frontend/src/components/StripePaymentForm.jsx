import { useState, useEffect, useCallback } from "react";
import { Elements, PaymentElement, useStripe, useElements } from "@stripe/react-stripe-js";
import { getStripePromise } from "@/lib/stripe";
import { Loader2 } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/**
 * Inner form rendered inside <Elements>.
 * Handles submit, inline card confirmation, and redirect-based payments.
 */
function CheckoutForm({ orderId, paymentIntentId, returnUrl, onSuccess, onError }) {
  const stripe = useStripe();
  const elements = useElements();
  const [processing, setProcessing] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!stripe || !elements) return;

    setProcessing(true);
    setErrorMessage("");

    try {
      const { error, paymentIntent } = await stripe.confirmPayment({
        elements,
        confirmParams: {
          return_url: returnUrl || window.location.href,
        },
        redirect: "if_required",
      });

      if (error) {
        setErrorMessage(error.message || "Payment failed. Please try again.");
        setProcessing(false);
        if (onError) onError(error);
        return;
      }

      // Inline payment succeeded (card) — confirm on the backend
      if (paymentIntent && paymentIntent.status === "succeeded") {
        try {
          const resp = await fetch(`${BACKEND_URL}/api/payment/confirm-stripe-payment`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              paymentIntentId: paymentIntent.id,
              orderId,
            }),
          });
          const data = await resp.json();
          if (data.success) {
            if (onSuccess) onSuccess(data);
          } else {
            setErrorMessage("Payment received but order confirmation failed. Please contact support.");
          }
        } catch (confirmErr) {
          console.error("Order confirmation failed:", confirmErr);
          setErrorMessage("Payment received but order confirmation failed. Please contact support.");
        }
      }
    } catch (err) {
      console.error("Payment error:", err);
      setErrorMessage("An unexpected error occurred. Please try again.");
      if (onError) onError(err);
    } finally {
      setProcessing(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4" data-testid="stripe-checkout-form">
      <PaymentElement
        options={{
          layout: "tabs",
        }}
      />
      {errorMessage && (
        <div className="bg-red-500/10 border border-red-500/30 p-3 text-sm text-red-400" data-testid="stripe-error-message">
          {errorMessage}
        </div>
      )}
      <button
        type="submit"
        disabled={!stripe || !elements || processing}
        className="w-full bg-[#FF3B30] hover:bg-[#D62F24] disabled:opacity-50 disabled:cursor-not-allowed text-white font-semibold py-3 px-4 transition-colors flex items-center justify-center gap-2"
        data-testid="stripe-pay-btn"
      >
        {processing ? (
          <>
            <Loader2 className="w-4 h-4 animate-spin" />
            Processing...
          </>
        ) : (
          "Pay Now"
        )}
      </button>
    </form>
  );
}

/**
 * StripePaymentForm — top-level component.
 *
 * Props:
 *  - amount      (number)  Total in dollars (e.g. 49.99)
 *  - orderId     (string)  The RPL order ID
 *  - customerEmail (string) Optional
 *  - customerName  (string) Optional
 *  - shipping    (object)  Optional shipping address
 *  - onSuccess   (fn)      Called after payment + backend confirm succeeds
 *  - onError     (fn)      Called on payment failure
 */
export default function StripePaymentForm({
  amount,
  orderId,
  customerEmail,
  customerName,
  shipping,
  onSuccess,
  onError,
}) {
  const [clientSecret, setClientSecret] = useState(null);
  const [publishableKey, setPublishableKey] = useState(null);
  const [paymentIntentId, setPaymentIntentId] = useState(null);
  const [returnUrl, setReturnUrl] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [prevAmount, setPrevAmount] = useState(null);

  // Create the initial PaymentIntent
  useEffect(() => {
    if (!amount || amount <= 0) return;

    let cancelled = false;

    async function createIntent() {
      setLoading(true);
      setError(null);
      try {
        const resp = await fetch(`${BACKEND_URL}/api/payment/create-intent`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            amount,
            orderId,
            customerEmail,
            customerName,
            shipping,
          }),
        });

        if (!resp.ok) {
          const errData = await resp.json().catch(() => ({}));
          throw new Error(errData.detail || `Failed to initialize payment (${resp.status})`);
        }

        const data = await resp.json();
        if (!cancelled) {
          setClientSecret(data.clientSecret);
          setPublishableKey(data.publishableKey);
          setPaymentIntentId(data.paymentIntentId);
          setReturnUrl(data.returnUrl);
          setPrevAmount(amount);
        }
      } catch (err) {
        console.error("Create payment intent error:", err);
        if (!cancelled) {
          setError(err.message || "Failed to initialize payment.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    createIntent();
    return () => { cancelled = true; };
    // Only run on mount — amount changes use the update path below
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [orderId]);

  // Update the PaymentIntent when amount changes (e.g. promo code applied)
  const updateIntent = useCallback(async (newAmount) => {
    if (!paymentIntentId || !newAmount || newAmount <= 0) return;
    if (newAmount === prevAmount) return;

    try {
      const resp = await fetch(`${BACKEND_URL}/api/payment/create-intent`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          paymentIntentId,
          amount: newAmount,
        }),
      });

      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed to update payment amount");
      }

      const data = await resp.json();
      if (data.clientSecret) setClientSecret(data.clientSecret);
      if (data.paymentIntentId) setPaymentIntentId(data.paymentIntentId);
      if (data.publishableKey) setPublishableKey(data.publishableKey);
      if (data.returnUrl) setReturnUrl(data.returnUrl);
      setPrevAmount(newAmount);
    } catch (err) {
      console.error("Update payment intent error:", err);
      setError(err.message || "Failed to update payment amount.");
    }
  }, [paymentIntentId, prevAmount]);

  useEffect(() => {
    if (amount && prevAmount && amount !== prevAmount && paymentIntentId) {
      updateIntent(amount);
    }
  }, [amount, prevAmount, paymentIntentId, updateIntent]);

  if (error) {
    return (
      <div className="bg-red-500/10 border border-red-500/30 p-4" data-testid="stripe-init-error">
        <p className="text-sm text-red-400">{error}</p>
        <button
          onClick={() => window.location.reload()}
          className="mt-2 text-sm font-medium text-[#FF3B30] underline hover:text-[#D62F24]"
        >
          Try again
        </button>
      </div>
    );
  }

  if (loading || !clientSecret || !publishableKey) {
    return (
      <div className="flex items-center justify-center py-8" data-testid="stripe-loading">
        <Loader2 className="w-6 h-6 animate-spin text-[#FF3B30]" />
        <span className="ml-2 text-sm text-[#A1A1AA]">Initializing payment...</span>
      </div>
    );
  }

  const stripePromise = getStripePromise(publishableKey);

  const elementsOptions = {
    clientSecret,
    appearance: {
      theme: "night",
      variables: {
        colorPrimary: "#FF3B30",
        colorBackground: "#0A0A0A",
        colorText: "#FFFFFF",
        colorDanger: "#FF453A",
        fontFamily: "system-ui, -apple-system, sans-serif",
        borderRadius: "0px",
        colorTextSecondary: "#A1A1AA",
      },
      rules: {
        ".Input": {
          border: "1px solid rgba(255, 255, 255, 0.1)",
          backgroundColor: "#1C1C1E",
        },
        ".Input:focus": {
          border: "1px solid #FF3B30",
          boxShadow: "none",
        },
        ".Tab": {
          border: "1px solid rgba(255, 255, 255, 0.1)",
          backgroundColor: "#1C1C1E",
        },
        ".Tab--selected": {
          border: "1px solid #FF3B30",
          backgroundColor: "#0A0A0A",
        },
      },
    },
  };

  return (
    <Elements stripe={stripePromise} options={elementsOptions}>
      <CheckoutForm
        orderId={orderId}
        paymentIntentId={paymentIntentId}
        returnUrl={returnUrl}
        onSuccess={onSuccess}
        onError={onError}
      />
    </Elements>
  );
}
