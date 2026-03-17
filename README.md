# Little Lemon API 🍋 - Meta APIs Course Capstone

This repository contains the final Capstone project for the **APIs** course by **Meta** on **Coursera**. The goal of this project is to build a fully functional RESTful API using Django REST Framework to manage the ordering system of a restaurant called Little Lemon. This project is a requirement to obtain the Meta APIs course certificate.

## 🚀 Features

The API was designed with different access levels and Role-Based Access Control (RBAC):

* **User Authentication:** User registration, login, and token generation powered by the **Djoser** library.
* **Role-Based Permissions:**
  * **Managers:** Can add, edit, or delete menu items, assign delivery crew members to specific orders, update order statuses, and manage user groups (add/remove staff).
  * **Delivery Crew:** Can view orders specifically assigned to them and update the order status to "Delivered".
  * **Customers:** Can browse menu items, add items to their shopping cart, and place orders.
* **Cart & Order Management:** Automated logic that converts shopping cart items into an official order, calculates total prices, and clears the cart automatically.
* **Filtering, Searching & Pagination:** Implementation of pagination and filters (e.g., search by category, order by price) on menu items and orders endpoints.
* **Throttling:** API rate limiting to protect the server from excessive requests (different limits for anonymous and authenticated users).

## 🛠️ Tech Stack

* Python 3
* Django
* Django REST Framework (DRF)
* Djoser (Token-based Authentication)
* Django-filter
* Pipenv (Virtual environment & package management)
* SQLite (Default database)

## ⚙️ How to Run Locally

1. **Clone or download the repository.**
2. **Open your terminal in the root folder** (where the `Pipfile` is located).
3. **Install the dependencies** by creating the virtual environment with Pipenv:
   ```bash
   pipenv install
   ```
4. **Activate the virtual environment:**
   ```bash
   pipenv shell
   ```
5. **Start the development server:**
   ```bash
   python manage.py runserver
   ```
6. The API will be up and running at `http://127.0.0.1:8000/api/`.

## 🧪 Testing the API (For the Coursera Peer Reviewer)

The database file (`db.sqlite3`) is intentionally included in this repository. It contains pre-configured test users to facilitate the peer-review process and test the different permission levels seamlessly.

Please check the **`notes.txt`** file located in the root directory to find the usernames and passwords for all roles (Superuser, Manager, Delivery Crew, and Customer).

You can test the endpoints directly through your browser using the DRF Browsable API (ensure you are logged into the `/admin` panel with the corresponding user) or by using API clients like Insomnia/Postman by passing the `Authorization: Token <your_token>` header.