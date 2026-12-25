
# COST.md · AI381 Churn API

Approximate list prices in USD for West Europe, rounded for teaching. Re-check the Azure pricing calculator before quoting prices because prices and free grants may change.

## Lab 3 and 4: Azure Container Apps (Consumption Plan, Scale to Zero)

| Item | Usage in a Teaching Week | Cost |
|---|---|---|
| churn-api, 0.5 vCPU / 1 GiB, about 5 active hours per week | about 9,000 vCPU-seconds and 18,000 GiB-seconds | inside the monthly free grant (180,000 vCPU-s, 360,000 GiB-s, 2M requests) |
| Log Analytics, 30-day retention | under 0.5 GB per month | about $1 |
| Storage account for Terraform state | a few KB | under $0.10 |
| **Total per month** | | **about $1** |

## Lab 5: The Same Deployment on AKS (Estimate Only: Students Do Not Create AKS)

| Item | Choice | Approximate Monthly Cost |
|---|---|---|
| Control plane | AKS Free tier (no uptime SLA) | $0 |
| Nodes | 2 × Standard_B2s (2 vCPU, 4 GiB), always on, 730 h | about $60–70 |
| Managed disks | 2 × 32 GB Standard SSD (OS) | about $5 |
| Load balancer + public IP | Standard | about $20 |
| Monitoring | Managed Prometheus + Grafana, small | about $10–20 |
| **Total per month** | | **about $95–115** |

## What This Tells Us

- A small, spiky API costs about 100 times less on Container Apps with scale to zero than on an always-on AKS cluster.
- AKS starts to pay off with many services, steady traffic, or needs that Container Apps cannot meet (custom operators, GPUs, service mesh).
- The biggest saving on AKS would be the cluster autoscaler plus spot nodes for non-critical work.

## Lab 6: LLM Benchmark (Qwen2.5:3B on Ollama)

The cloud-size configuration was simulated locally using Docker with limits of 2 vCPUs and 4 GiB RAM. It was not deployed to Azure. The hourly cost below is an estimate used for comparison.

### Benchmark Summary

| Where | Concurrency | Total Tokens/s | Cost While Running | Cost per 1M Tokens |
|---|---:|---:|---|---:|
| Laptop CPU | 4 | 17.7 | Electricity only | Approximately $0 |
| Cloud-size local simulation | 1 | 2.9 | $0.216/hour | $20.66 |
| Cloud-size local simulation | 4 | 4.4 | $0.216/hour | $13.74 |

### Cloud-Size Benchmark Details

**Model:** Qwen2.5:3B  
**Hardware:** 2 vCPU, 4 GiB RAM  
**Processor:** CPU  
**Requests:** 4 per concurrency level  
**Maximum tokens:** 64  
**Estimated hourly cost:** $0.216

| Concurrency | TTFT Median (s) | TTFT Worst (s) | Tokens/s (All Requests) | Cost per 1M Tokens (USD) |
|---:|---:|---:|---:|---:|
| 1 | 0.52 | 0.62 | 2.9 | 20.66 |
| 4 | 15.55 | 30.76 | 4.4 | 13.74 |

### Performance Analysis

The cloud-size configuration was tested locally using Docker with a limit of 2 vCPUs and 4 GiB of RAM.

At concurrency 1, the model achieved 2.9 tokens per second with a median Time to First Token (TTFT) of 0.52 seconds and a worst TTFT of 0.62 seconds.

At concurrency 4, total throughput increased to 4.4 tokens per second, while median TTFT increased to 15.55 seconds and worst TTFT reached 30.76 seconds.

Higher concurrency improves overall throughput by allowing multiple requests to be processed simultaneously. However, it increases individual response latency because CPU resources are shared between requests.

The cost per million tokens is calculated using the estimated hourly cost of $0.216:

Cost per 1M tokens = (Hourly Cost / (Tokens per Second × 3600)) × 1,000,000.

### Observations

- Concurrency 1 provides lower time to first token.
- Concurrency 4 increases total throughput.
- Higher concurrency increases response latency because CPU resources are shared between requests.
- The cost per million tokens decreases at higher concurrency due to improved resource utilization.
- The cloud-size results represent a local Docker simulation, not an actual Azure deployment.
