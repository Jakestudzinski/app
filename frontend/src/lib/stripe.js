import { loadStripe } from "@stripe/stripe-js";

/**
 * Stripe loader utility.
 * The publishable key comes from the payment gateway dynamically,
 * NOT from a local env var. This caches the Stripe instance per key.
 */
const stripeCache = {};

export function getStripePromise(publishableKey) {
  if (!publishableKey) {
    throw new Error("Stripe publishable key is required");
  }
  if (!stripeCache[publishableKey]) {
    stripeCache[publishableKey] = loadStripe(publishableKey);
  }
  return stripeCache[publishableKey];
}
