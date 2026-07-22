const BASE = '/api'

async function post(endpoint, data) {
  const res = await fetch(`${BASE}/${endpoint}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Request failed (${res.status})`)
  }
  return res.json()
}

export async function analyzeIncident(data) {
  const endpoints = ['summary', 'timeline', 'hypotheses', 'biases', 'actions', 'report']
  const settled = await Promise.allSettled(endpoints.map(ep => post(ep, data)))

  const [summary, timeline, hypotheses, biases, actions, report] = settled.map(r =>
    r.status === 'fulfilled' ? r.value : { error: r.reason?.message || 'Request failed' }
  )

  return { summary, timeline, hypotheses, biases, actions, report }
}

export const SAMPLE_DATA = {
  logs: `2024-01-15 14:19:45 [INFO]  DeploymentAgent: v2.4.1 deployment started
2024-01-15 14:22:13 [INFO]  DeploymentAgent: v2.4.1 deployment completed successfully
2024-01-15 14:22:15 [INFO]  HealthCheck: All services reporting healthy
2024-01-15 14:23:00 [ERROR] PaymentService: Gateway timeout after 30s (attempt 1/3)
2024-01-15 14:23:30 [ERROR] PaymentService: Gateway timeout after 30s (attempt 2/3)
2024-01-15 14:24:00 [ERROR] PaymentService: Gateway timeout after 30s (attempt 3/3)
2024-01-15 14:24:01 [ERROR] CheckoutController: Payment processing failed - max retries exceeded
2024-01-15 14:24:02 [WARN]  OrderService: Order #78432 rolled back due to payment failure
2024-01-15 14:35:00 [ERROR] PaymentService: 47 failed payment attempts in last 10 minutes
2024-01-15 14:36:11 [INFO]  AlertManager: PagerDuty alert triggered - checkout_failure_rate > 90%`,

  error_traces: `PaymentGatewayException: Connection timeout
    at PaymentClient.charge(payment_client.py:145)
    at PaymentService.process_payment(payment_service.py:89)
    at CheckoutController.checkout(checkout.py:234)
    at app.route('/checkout')(app.py:12)
Caused by: requests.exceptions.ReadTimeout: HTTPSConnectionPool(
    host='api.stripe.com', port=443): Read timed out. (read timeout=30)

Note: This exception occurred 47 times between 14:23 and 14:36 UTC.`,

  deployment_notes: `Version 2.4.1 deployed 2024-01-15 at 14:22 UTC by engineer jsmith
Changes in this release:
  - Updated payment gateway client library: stripe-python v3.1.2 → v4.0.0 (major version bump)
  - Added SSL certificate pinning for payment API calls
  - Increased payment retry attempts: 1 → 3
  - PAYMENT_TIMEOUT env variable: accidentally reverted to 30s (intended value was 60s)
  - Bumped React frontend dependency: 18.2 → 19.0

Previous stable version: v2.4.0 (deployed 2024-01-10, no incidents reported)
Rollback procedure: deploy tag v2.4.0 via CI/CD pipeline`,

  user_complaints: `14:23 - Twitter @customer_8821: "Tried to checkout 3 times, payment keeps failing!"
14:25 - App store review: "App crashed during payment, cart is now empty and I lost my order"
14:28 - Support ticket #4521: Customer unable to complete purchase, error: "Payment processing failed"
14:31 - Twitter @angry_customer: "This is ridiculous, been trying to buy for 10 minutes with no luck"
14:35 - Support ticket #4526: Agent reports 5 more customers calling about payment failures
14:38 - Slack #incidents: Revenue team reports ~$12,000 in lost orders since 14:23`,

  description: `Production incident: The e-commerce checkout flow started failing approximately 1 minute after deployment v2.4.1 at 14:22 UTC on 2024-01-15.

All payment attempts are timing out after 30 seconds. Approximately 100% of checkout attempts are failing. Users receive a generic "Payment processing failed" error.

The Stripe status page shows no ongoing incidents on their end. This appears to be an internal issue. Revenue impact is significant as no orders are completing.

Incident declared at 14:36 UTC. On-call engineer paged.`,
}