\# FlagShip 🚩



A high-performance, distributed Feature Flagging \& Experimentation platform. 

Designed to decouple feature rollout from code deployment, enabling safer releases and A/B testing at scale.



\## 🏗 Architecture

FlagShip separates the \*\*Control Plane\*\* (Management) from the \*\*Data Plane\*\* (Evaluation) to ensure high availability and low latency.



\* \*\*Backend:\*\* Python (FastAPI) with Async SQLAlchemy.

\* \*\*Storage:\*\* PostgreSQL (Relational Data) + Redis (Read-Through Cache).

\* \*\*SDK:\*\* Smart Python Client with local evaluation and deterministic hashing (MurmurHash3).

\* \*\*Protocols:\*\* REST API for management; Polling w/ ETag support for SDKs.



\## 🚀 Key Features

\* \*\*latency < 10ms:\*\* Rules are cached in Redis and evaluated locally within the SDK.

\* \*\*Targeting Rules:\*\* Roll out features to specific users (e.g., `email ENDS\_WITH @vip.com`).

\* \*\*Percentage Rollouts:\*\* Deterministic bucketing ensures users stay in the same variant across sessions.

\* \*\*Real-time Updates:\*\* Event-driven cache invalidation propagates flag changes instantly.

\* \*\*Analytics:\*\* Tracks exposure events to measure the impact of features.



\## 🛠 Tech Stack

\* \*\*Language:\*\* Python 3.11+

\* \*\*Framework:\*\* FastAPI

\* \*\*Database:\*\* PostgreSQL \& Redis

\* \*\*Infrastructure:\*\* Docker \& Docker Compose

\* \*\*Testing:\*\* Pytest (Unit) \& Locust (Load)



\## ⚡ Quick Start



1\. \*\*Start Infrastructure\*\*

&nbsp;  ```bash

&nbsp;  docker-compose up -d



2.Install Dependencies



Bash



pip install -r requirements.txt



3.Run the Server



Bash



uvicorn app.main:app --reload



4.Run the Demo SDK



Bash



python run\_demo.py



5\.🧪 Testing

Unit Tests: Verify rule precedence and hashing consistency.



Bash



pytest test\_sdk.py

Load Tests: Simulate high-concurrency traffic.



Bash



locust -f locustfile.py

