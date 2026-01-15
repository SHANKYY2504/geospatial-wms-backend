# Geospatial Backend System - Backend Developer Intern Task

A high-performance backend system for managing, visualizing, and searching geospatial datasets. [cite_start]This project integrates **FastAPI**, **PostgreSQL/PostGIS**, and **GeoServer** to provide a seamless WMS publishing workflow with strict user isolation [cite: 3-11].

## 🚀 Features

* [cite_start]**User Isolation:** Strict data separation between User A and User B. User A cannot access or search User B's layers [cite: 38-44].
* [cite_start]**Automated WMS Publishing:** Uploading a GeoTIFF or GeoJSON automatically creates a Store and Layer in GeoServer via REST API [cite: 5, 65-69].
* [cite_start]**Spatial Search:** Cesium-optimized search API allowing queries by keyword, bounding box, and proximity [cite: 7-10].
* [cite_start]**Layer Management:** Full CRUD capabilities for geospatial layers with automatic cleanup of files and database records [cite: 99-105].
* [cite_start]**Styling:** Support for uploading and applying SLD styles to layers [cite: 125-131].
* [cite_start]**Secure Auth:** JWT-based authentication[cite: 44].

---

## 🛠️ Tech Stack

* **Backend:** FastAPI (Python)
* [cite_start]**Database:** PostgreSQL 15 + PostGIS 3.3 [cite: 35]
* [cite_start]**Map Server:** GeoServer (Dockerized) [cite: 34]
* **ORM:** SQLAlchemy + GeoAlchemy2
* **Migration:** Alembic
* [cite_start]**Containerization:** Docker & Docker Compose 

---

## ⚙️ Setup & Installation

### Prerequisites
* Docker & Docker Compose
* Python 3.9+ (Optional, for local debugging)

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd geoserver-postgis-stack


2. Start Services (One-Command Setup)
We use Docker Compose to spin up the Database and GeoServer.

docker-compose up -d
Wait ~1 minute for GeoServer to fully initialize.

3. Backend Setup
The backend runs locally to interact with the Dockerized services.

A. Create Virtual Environment:
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

B. Install Dependencies:
pip install -r requirements.txt

C. Database Migration: Create the tables in PostGIS.
alembic upgrade head

D. Seed Users: Create the default userA and userB .
python initial_data.py

E. Run the Server:
uvicorn app.main:app --reload
API will be available at: http://localhost:8000

🔒 User Isolation Strategy
Per the requirements, strict isolation is enforced at two levels :

Database Level:

Every API request is scoped to the authenticated user using JWT.

Database queries filter by owner_id. A user can never query the Layer table for records belonging to another ID.

GeoServer Level (Workspace Isolation):


User A is assigned the workspace userA_ws .


User B is assigned the workspace userB_ws.

When uploading data, the backend dynamically checks the user's identity and places the Store/Layer into their specific workspace.

Deletion of a layer removes it only from that specific workspace.

🧪 Demonstration Steps
Use the included Postman Collection (postman_collection.json) to verify the workflow .

Scenario 1: User A Workflow
Login: Send POST /api/login/access-token with userA / passwordA.

Upload: Upload a GeoTIFF (e.g., swiss_image.tif).

Result: API returns a WMS URL.

Verification: Open GeoServer Web UI (http://localhost:8080/geoserver). Check userA_ws to see the new layer.

Search: Call GET /api/me/search?q=swiss.

Result: Returns the layer details with bbox and center.

Scenario 2: User B Isolation
Login: Send POST /api/login/access-token with userB / passwordB.

Check Layers: Call GET /api/me/layers.

Result: Empty list [] (User B cannot see User A's data).

Upload: Upload a GeoJSON (e.g., india_boundaries.json).

Result: A new layer is created in userB_ws.

Verify Separation:

User A's search will not find User B's india_boundaries.

📡 API Reference
Method,Endpoint,Description
POST,/api/login/access-token,Login to get JWT Token
POST,/api/me/uploads,Upload GeoTIFF/GeoJSON and publish to WMS
GET,/api/me/layers,List all layers owned by current user
DELETE,/api/me/layers/{id},"Delete layer from DB, Disk, and GeoServer"
GET,/api/me/search,"Spatial search (Keywords, BBox, Proximity)"
POST,/api/me/styles,Upload SLD style file
PUT,/api/me/layers/{id}/style,Apply a style to a layer