# ADR · Record fulfillment transitions as events

**Decision.** Store successful shipment transitions in a dedicated SQLite table. Keep the current order status on the order for catalog operations. Put both writes in one transaction on the request connection.

**Context.** At merged Milestone 5 (`556e24d`), a conditional update protects the processing-to-shipped transition. The authenticated principal comes from an unexpired server-side session joined to the current user role. The shipment handler retains neither the principal nor the time. A dispute over a shipment therefore cannot be attributed using the stored order alone. The placement date describes a different action.

| Alternative | Tradeoff |
|---|---|
| Add nullable shipped-by and shipped-at columns to orders | Simple current-state reads. New transition types would require more columns or overwrite existing attribution. Access to the ordinary order row would also expose audit fields to more queries. |
| Add one row per successful transition | Captures actor, transition and UTC time together. Reviewing history costs an indexed lookup. Every writer must honor the transaction contract. |

**Consequences.** Only shipment is supported today. Fixed transition checks and a unique order/event-type key encode the current rule of one shipment per order. A future transition or a workflow allowing re-shipment requires an explicit schema and policy review. Old shipped orders have unknown actor and time. Migration adds no events for them. Foreign keys retain referenced actors and orders. A later account retention or deletion policy must resolve these references.

The application exposes only a read-only, administrator-scoped history. A successful event identifies the authenticated account and the local server time. Shared or compromised credentials, host clock errors and direct database edits limit what that evidence can establish. Filesystem administrators can rewrite the database. Denied attempts, physical dispatch, off-host retention and tamper detection are separate concerns.
