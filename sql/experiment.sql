-- The input is one released randomized customer record per row.
DROP VIEW IF EXISTS arm_metrics;
CREATE VIEW arm_metrics AS
SELECT segment, COUNT(*) AS users, SUM(conversion) AS converters,
 1.0*SUM(conversion)/NULLIF(COUNT(*),0) AS conversion_rate,
 1.0*SUM(visit)/NULLIF(COUNT(*),0) AS visit_rate,
 SUM(spend)/NULLIF(COUNT(*),0) AS revenue_per_customer
FROM experiment GROUP BY segment;
