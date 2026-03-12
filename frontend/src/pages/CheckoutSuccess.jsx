import { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import { CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { Button } from "../components/ui/button";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/**
 * Success page for redirect-based payments (Klarna, Affirm, etc.).
 *
 * After Stripe redirects -> gateway redirect -> this page,
 * the URL will contain:
 *   ?payment_intent=pi_xxx&payment_intent_client_secret=pi_xxx_secret_xxx&redirect_status=succeeded
 *
 * We read those params, confirm the payment with the backend, and show the result.
 */
export const CheckoutSuccess = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState("loading");
  const [orderId, setOrderId] = useState(null);

  const paymentIntentId = searchParams.get("payment_intent");
  const redirectStatus = searchParams.get("redirect_status");

  useEffect(() => {
    if (!paymentIntentId) {
      setStatus("error");
      return;
    }

    if (redirectStatus !== "succeeded") {
      setStatus("failed");
      return;
    }

    let cancelled = false;

    async function confirmPayment() {
      try {
        const resp = await fetch(`${BACKEND_URL}/api/payment/confirm-stripe-payment`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            paymentIntentId,
            orderId: searchParams.get("ref") || "",
          }),
        });

        const data = await resp.json();
        if (!cancelled) {
          if (data.success) {
            setOrderId(data.orderId);
          }
          setStatus("success");
        }
      } catch (err) {
        console.error("Confirm payment error:", err);
        if (!cancelled) {
          setStatus("success");
        }
      }
    }

    confirmPayment();
    return () => { cancelled = true; };
  }, [paymentIntentId, redirectStatus, searchParams]);

  if (status === "loading") {
    return (
      <div className="min-h-screen py-20 flex flex-col items-center justify-center" data-testid="checkout-success-loading">
        <Loader2 className="w-8 h-8 animate-spin text-[#FF3B30]" />
        <p className="mt-4 text-[#A1A1AA]">Confirming your payment...</p>
      </div>
    );
  }

  if (status === "failed") {
    return (
      <div className="min-h-screen py-20" data-testid="checkout-success-failed">
        <div className="max-w-xl mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-[#0A0A0A] border border-white/10 p-8 text-center"
          >
            <div className="w-16 h-16 bg-red-500/20 rounded-full flex items-center justify-center mx-auto mb-5">
              <XCircle className="w-8 h-8 text-[#FF3B30]" />
            </div>
            <h1 className="text-2xl font-bold text-white mb-2">Payment Not Completed</h1>
            <p className="text-[#A1A1AA] mb-6">
              Your payment was not successful. No charges were made.
            </p>
            <Button
              onClick={() => navigate('/checkout')}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none w-full h-12"
              data-testid="checkout-try-again-btn"
            >
              Try Again
            </Button>
          </motion.div>
        </div>
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className="min-h-screen py-20" data-testid="checkout-success-error">
        <div className="max-w-xl mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-[#0A0A0A] border border-white/10 p-8 text-center"
          >
            <h1 className="text-2xl font-bold text-white mb-2">Something Went Wrong</h1>
            <p className="text-[#A1A1AA] mb-6">
              We couldn't verify your payment. If you were charged, please contact support at support@redpep.shop.
            </p>
            <Button
              onClick={() => navigate('/')}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none w-full h-12"
              data-testid="checkout-return-home-btn"
            >
              Return Home
            </Button>
          </motion.div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen py-20" data-testid="checkout-success-confirmed">
      <div className="max-w-xl mx-auto px-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="bg-[#0A0A0A] border border-white/10 p-8 text-center"
        >
          <div className="w-16 h-16 bg-[#34C759]/20 rounded-full flex items-center justify-center mx-auto mb-5">
            <CheckCircle2 className="w-8 h-8 text-[#34C759]" />
          </div>
          <h1 className="text-2xl font-bold text-white mb-1">Payment Successful!</h1>
          {orderId && (
            <p className="text-[#A1A1AA] mb-2">
              Order <span className="text-white font-semibold">#{orderId}</span> has been confirmed.
            </p>
          )}
          <p className="text-sm text-[#A1A1AA] mb-6">You will receive a confirmation email shortly.</p>
          <Button
            onClick={() => navigate('/shop')}
            className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none w-full h-12"
            data-testid="checkout-continue-shopping-btn"
          >
            Continue Shopping
          </Button>
          <p className="text-[10px] text-[#52525B] mt-4">
            Questions? Email support@redpep.shop
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default CheckoutSuccess;
