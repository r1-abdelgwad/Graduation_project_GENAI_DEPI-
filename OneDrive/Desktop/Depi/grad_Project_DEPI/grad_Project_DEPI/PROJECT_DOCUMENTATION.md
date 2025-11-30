# Nexon Smart Assistant - Project Documentation

## 1. Project Planning

### Overview
**Nexon Smart Assistant** is an intelligent e-commerce platform specializing in laptops. It integrates a modern web interface with an AI-powered chatbot to provide a seamless shopping experience. The system leverages a Large Language Model (LLM) to understand natural language queries (in English and Arabic) and interact with a SQL database to recommend products.

### Objectives
*   **AI-Driven Search**: Enable users to find products using natural language (e.g., "I want a gaming laptop under 30000 EGP").
*   **Bilingual Support**: Full support for both Arabic and English in the UI and Chatbot.
*   **Dynamic Data**: Real-time synchronization between the website inventory and the database.
*   **User Experience**: A premium, responsive design with intuitive navigation.

### Technology Stack
*   **Frontend**: React.js, Vite, Tailwind CSS.
*   **Backend**: FastAPI (Python).
*   **Database**: Microsoft SQL Server.
*   **AI/LLM**: Ollama (Llama 3), LangChain.
*   **Infrastructure**: Docker (optional for deployment).

---

## 2. Stakeholder Analysis

| Stakeholder | Role | Needs & Expectations |
| :--- | :--- | :--- |
| **Customers** | End Users | - Easy way to find laptops based on needs (gaming, work, study).<br>- Accurate pricing and specifications.<br>- Fast and responsive interface.<br>- Helpful AI guidance. |
| **Store Owners** | Administrators | - Automated sales support via chatbot.<br>- Centralized inventory management (SQL Database).<br>- Increased user engagement and conversion rates. |
| **Developers** | Technical Team | - Clean, modular codebase (Frontend/Backend separation).<br>- Scalable architecture.<br>- Easy debugging and maintenance tools. |

---

## 3. Database Design

The project uses a relational database (SQL Server) with a primary table for inventory.

### Schema: `laptops` Table

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `laptop_id` | `INT` (PK) | Unique identifier for each laptop. |
| `name` | `VARCHAR` | Model name (e.g., "Lenovo Legion 5"). |
| `brand` | `VARCHAR` | Manufacturer (e.g., "Lenovo", "Dell"). |
| `price` | `DECIMAL` | Price in EGP. |
| `cpu` | `VARCHAR` | Processor specifications. |
| `gpu` | `VARCHAR` | Graphics card specifications. |
| `ram` | `VARCHAR` | Memory capacity and type. |
| `storage` | `VARCHAR` | Storage capacity and type (SSD/HDD). |
| `display_size` | `VARCHAR` | Screen size and resolution. |
| `image_path` | `VARCHAR` | Path to the product image (e.g., `/images/1.png`). |
| `stock_quantity`| `INT` | Number of units available. |

### Key Features
*   **Optimized Queries**: The chatbot generates optimized T-SQL queries (e.g., `WHERE gpu LIKE '%RTX%'`) to fetch relevant results.
*   **Scalability**: Designed to handle thousands of products with efficient indexing.

---

## 4. UI/UX Design

### Design Philosophy
The user interface follows a **"Premium Tech"** aesthetic, utilizing a clean, monochrome color palette (Black, White, Gray) with high-quality imagery to emphasize the products.

### Key Components

#### 1. Home Page (`Home.jsx`)
*   **Hero Section**: High-impact visual with a clear Call to Action (CTA).
*   **Featured Products**: A dynamic grid displaying top laptops fetched directly from the database.
*   **Responsive Layout**: Adapts seamlessly to Desktop, Tablet, and Mobile screens.

#### 2. Product Details (`ProductDetails.jsx`)
*   **Dynamic Routing**: Accessible via `/product/{id}`.
*   **Detailed Specs**: Structured table view of technical specifications.
*   **Visual Gallery**: Interactive image viewer.

#### 3. Nexon Assistant (Chatbot)
*   **Floating Interface**: Always accessible via a floating action button (FAB) at the bottom right.
*   **Conversational UI**: Bubble-style chat interface resembling modern messaging apps.
*   **Rich Media Responses**: The bot returns "Product Cards" containing images, names, and prices, which are clickable and link directly to the product details page.
*   **Bilingual**: Automatically detects and responds in the user's language (Arabic/English).

### User Flow
1.  **Discovery**: User lands on Home Page -> Browses "Featured" OR opens Chatbot.
2.  **Search/Ask**: User asks "Best laptop for coding?" -> Bot queries DB -> Returns recommendations.
3.  **Details**: User clicks a product card -> Navigates to Product Details page.
4.  **Action**: User views full specs -> Decides to purchase (future scope).
