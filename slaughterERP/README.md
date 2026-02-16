<!-- Banner Image -->
<p align="center">
  <img src="https://i.imgur.com/8SgR2aW.png" alt="Slaughterhouse ERP Banner" width="800"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/django-5.1.6-green.svg" alt="Django Version">
  <img src="https://img.shields.io/badge/docker-20.10-blue.svg" alt="Docker Version">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License">
</p>

# 🐔 SlaughterERP Core Service

The **SlaughterERP** service is the **central kernel** of the Slaughterhouse ERP system, designed specifically for poultry farms (chickens, turkeys, etc.).  
It handles master data and provides a **single source of truth** for other microservices, ensuring consistency and integrity of critical business information.

---

## 📖 Service Overview

This service is responsible for managing the **core entities** of the system, including:

- User accounts and roles
- Products, categories, and units
- Contacts and ownership
- Geographical and transportation data

By centralizing this data, all other services (inventory, sales, logistics) can rely on a consistent dataset, reducing redundancy and errors.

---

## ✨ Features

- **User and Role Management**: Define users, assign roles, and control permissions.
- **Product Catalog**: Manage products, categories, and measurement units.
- **Contact & Owner Management**: Store and manage all contacts and ownership information.
- **Centralized Core Data**: Provides consistent data to other microservices.
- **RESTful API**: Fully documented API with Swagger and Redoc.
- **Dockerized**: Simple container-based deployment.

---

## 🗂️ Data Models

### Accounts
- **Role**: Represents system roles (Admin, Manager, Worker).  
- **CustomUser**: Extends Django’s user model with roles.  
- **Contact**: Stores contact information of individuals or organizations.

### Product
- **Unit**: Defines units of measurement (`kg`, `pcs`, `liter`).  
- **ProductCategory**: Groups products into categories (`Meat`, `By-products`).  
- **Product**: Represents products with details like name, code, category, and unit.

### Core
- **Ownership**: Tracks product ownership and transfers.  
- **City**: Stores geographical location data.  
- **Agriculture**: Tracks farm production and outputs.  
- **Transportation**: Manages transportation data for logistics.

---

## 🌐 API Endpoints

The service exposes RESTful endpoints under `/api/v1/`:

| Resource                  | Description |
|----------------------------|------------|
| `/accounts/`               | Manage users, roles, and contacts |
| `/product/`                | Manage products, categories, and units |
| `/core/ownership/`         | Manage ownership data |
| `/core/transportation/`    | Manage transport and logistics data |

**API Documentation:**

- Swagger UI: `/api-docs/swagger/`  
- Redoc: `/api-docs/redoc/`  

---

## 🐳 Docker Deployment

### Build and Run

```bash
# Build docker images
docker-compose build

# Start the services
docker-compose up -d
