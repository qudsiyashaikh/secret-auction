# 🔨 Secret Auction 


<img width="577" height="411" alt="Screenshot 2026-12-05 195103" src="https://github.com/user-attachments/assets/8ca98fae-aa82-48fa-a7b8-3ae902b1c82b" />



A blind-bidding auction web application built with **Django** as part of my **60-Day Unique Python Projects Challenge**. Multiple participants place secret bids without seeing prior amounts, and the app declares the highest bidder once bidding closes.

## 🛠️ Tech Stack Used
* **Python** (Bid Validation & Maximum Bid Selection Logic)
* **Django** (Web Framework, POST Action Handling & Template Rendering)
* **HTML5 & CSS3** (Auction Interface)

## 🎯 Features
* Collects multiple secret bids and tracks total bid count cleanly.
* Validates bidder names and positive bid amounts.
* Determines the highest bidder upon closing the auction with instant reset support.
* CSRF-protected form submissions tested locally on Brave Browser.

## ▶️ How to Run Locally
```bash
python app.py
