# Eitaa Product Extractor & AI Classifier 🚀

An automated, intelligent pipeline designed to search, extract, and classify product advertisements from the **Eitaa** social media platform. This project leverages **Selenium** for web automation, **GPT-4 (via G4F)** for content validation, **Redis** for efficient queue management, and **SQLite** for persistent data storage.



---

## 🌟 Key Features

* **AI-Driven Keyword Generation**: Dynamically generates niche-specific Persian keywords to find relevant shop channels.
* **Dual-Layer AI Validation**:
    * **Channel Validation**: Analyzes biographies to filter out irrelevant or low-quality channels.
    * **Post Validation**: A strict product filter that distinguishes actual product listings (with price, size, etc.) from general channel posts.
* **Headless Architecture**: Fully optimized to run inside Docker containers using Headless Chrome.
* **Asynchronous-like Pipeline**: Uses **Redis** as a message broker to decouple data extraction from database operations.
* **Persistent Storage**: Validated product data is stored in a structured SQLite database for easy access.

---

## 🏗 Workflow Architecture

1.  **Scraping Phase**: `extraction_of_products_from_eitaa.py` uses Selenium to browse Eitaa Web, searching for keywords provided by AI.
2.  **Filtering Phase**: AI evaluates each channel and post based on the `CATEGORY_NAME` to ensure high data quality.
3.  **Queueing Phase**: Relevant posts are saved as JSON files and then pushed into a Redis `lpush` queue.
4.  **Persistence Phase**: `queing_and_saving.py` monitors the Redis queue and migrates the data into the final SQLite database.

---

## 📁 Project Structure

| File | Description |
| :--- | :--- |
| `extraction_of_products_from_eitaa.py` | The main engine responsible for scraping and AI classification. |
| `queing_and_saving.py` | Handles Redis queue operations and SQLite database management. |
| `Dockerfile` | Defines the environment, installs Chrome, and sets up dependencies. |
| `docker-compose.yml` | Orchestrates the Python application and Redis service containers. |
| `requirements.txt` | List of necessary Python libraries. |

---

## 🚀 Getting Started

### Prerequisites

* [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) installed.
* A valid Eitaa account for initial authentication.

### Installation & Execution

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/ALI-Hash1/amadast_project.git
    ```

2.  **Configure Environment**:
    Open `extraction_of_products_from_eitaa.py` and set your desired `CATEGORY_NAME`.

3.  **Run the Pipeline**:
    ```bash
    docker-compose up --build
    ```

> **Note**: On the first run, you will need to handle the Eitaa login via the phone number verification. Since the browser runs in headless mode inside Docker, ensure your script is pre-authenticated or handle the session appropriately.

---

## 🛠 Tech Stack

* **Language**: Python 3.10
* **Automation**: Selenium WebDriver
* **AI Engine**: G4F (GPT-4 Free framework)
* **Message Broker**: Redis
* **Database**: SQLite
* **Containerization**: Docker & Docker Compose

---

## 📝 Database Schema

The SQLite database (`eitaa_products.db`) contains the following structure in the `posts` table:

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | TEXT | Primary Key (Post Identifier) |
| `message` | TEXT | Extracted product description/text |
| `image_url` | TEXT | URL or Base64 string of the product image |
| `created_at` | TIMESTAMP | Record creation time |


---

## ⚠️ Disclaimer
This tool is for educational purposes only. Users are responsible for complying with
