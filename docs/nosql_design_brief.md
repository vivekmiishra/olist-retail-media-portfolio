# NoSQL design brief (Task 1, Part B)

### Document structure

The proposed design uses a combination of embedded documents and references. Each order is stored as a single document, with its items, payment details, review and a snapshot of the customer's city and state embedded within it. These details are generally accessed together, so keeping them in one document avoids additional joins. The embedded arrays are small, with a maximum of 21 items per order, so there is no risk of oversized documents. Sellers and products are referenced by ID, because the same sellers and products are linked to thousands of orders and their information may change independently.

Each order item also stores a copy of its English category name. This follows the extended reference pattern and allows category revenue reports without a `$lookup`. If a category name changes, older orders keep the previous name, which is acceptable for historical sales reporting.

### Comparison of NoSQL models

| Model | How it stores data | Retail media use case |
|---|---|---|
| Key-value (Redis) | Values in memory, retrieved by a unique key | Real-time budget pacing and frequency-cap counters |
| Document (MongoDB) | Flexible, JSON-like documents with queries and indexing | Order records and campaign configurations that vary by brand |
| Column-family (Cassandra) | Wide rows partitioned by key, for high-volume writes | Ad impressions and click events by campaign and date |
| Graph (Neo4j) | Nodes and relationships explored with graph queries | "Also bought" sponsored recommendations and lookalike audiences |

### CAP theorem

The CAP theorem explains the trade-off distributed databases face during a network partition: they must prioritise either consistency, where every read reflects the latest write, or availability, where every request still receives a response. In a MongoDB replica set, one primary node handles writes. With majority write concern, a partitioned group without a majority cannot accept writes, so MongoDB prioritises consistency (CP). This matters for order processing and advertising billing, where recording a sale twice or missing one could mean charging a brand incorrectly.

MongoDB also allows flexibility. Where slightly outdated data has little impact, such as a sponsored-product carousel, the `secondaryPreferred` read preference serves reads from a secondary replica, trading some staleness for better availability and lower response times. Cassandra is generally associated with AP behaviour and suits high-volume impression logs, where a short delay in counts is acceptable as long as no advertising events are lost.
