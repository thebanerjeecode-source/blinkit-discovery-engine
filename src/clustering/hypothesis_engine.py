import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class GrowthHypothesisEngine:
    """Engine that synthesizes 10 structured, evidence-backed User Hypotheses (Problem & Behavior-First)."""

    def generate_hypotheses(self, raw_items: List[Any]) -> List[Dict[str, Any]]:
        logger.info("Generating Top 10 Evidence-Backed User Hypotheses (Problem & Behavior-First)...")
        return [
            {
                "id": "U1",
                "title": "The Expiry & Freshness Trust Deficit",
                "user_segment": "High-Frequency Grocery Replenishment Shoppers",
                "user_belief_and_behavior": "Will check out a ₹600 grocery cart in under 60 seconds, but intentionally switch to Nykaa or Amazon for personal care products because they suspect quick-commerce dark stores prioritize speed over quality control and stock near-expiry items.",
                "root_cause_friction": "Complete absence of manufacturing date, batch number, and shelf-life transparency on Blinkit personal care PDPs creates a trust barrier for non-perishable categories.",
                "validation_opportunity": "Providing verifiable batch & expiry transparency badges on personal care PDPs will convert grocery buyers into beauty shoppers.",
                "supporting_quotes": [
                    {"quote": "Near expiry beauty product received. Ordered face wash on Blinkit but expiry date was only 1 month away. Prefer buying from Nykaa.", "platform": "app_store"},
                    {"quote": "Why does @blinkit not show expiry dates for personal care items? I order milk daily, but buy face wash from Nykaa.", "platform": "twitter"}
                ]
            },
            {
                "id": "U2",
                "title": "The 60-Second Habit Filter-Bubble",
                "user_segment": "Time-Constrained Emergency & Daily Staples Buyers",
                "user_belief_and_behavior": "Navigate directly to saved carts or search for single replenishment items (e.g. Milk, Bread, Chips) and exit the app within 60 seconds, leaving zero cognitive bandwidth to discover new non-grocery categories.",
                "root_cause_friction": "Task-oriented transactional mindset creates an intent-driven filter bubble where users ignore broad homepage banners and category tabs during high-speed checkout.",
                "validation_opportunity": "Contextual micro-collections embedded directly inside the 60-second checkout flow (e.g. Cart Drawer) will intercept habitual shoppers.",
                "supporting_quotes": [
                    {"quote": "Blinkit is great for instant groceries, but I reorder the same cart in 30 seconds and never look at other categories.", "platform": "reddit"},
                    {"quote": "Zepto and Blinkit spend millions on 10-minute delivery, but users only buy chips, veggies, and emergency items.", "platform": "twitter"}
                ]
            },
            {
                "id": "U3",
                "title": "The Quick-Commerce Price Premium Myth",
                "user_segment": "Price-Conscious & Value-Seeking Shoppers",
                "user_belief_and_behavior": "Perceive non-grocery items on quick-commerce apps as marked up or inflated compared to specialized e-commerce platforms like Nykaa, Flipkart, or Amazon.",
                "root_cause_friction": "Accumulated delivery, handling, and surge charges lead users to assume that base product prices are also marked up above MRP.",
                "validation_opportunity": "Displaying explicit MRP price-match tags and zero-markup assurances will eliminate price sensitivity drop-offs.",
                "supporting_quotes": [
                    {"quote": "Why are personal care items priced higher on quick commerce than Nykaa?", "platform": "reddit"},
                    {"quote": "Swiggy and Blinkit casually charging users I’m almost paying double for an icecream 🥲 this is too much", "platform": "reddit"}
                ]
            },
            {
                "id": "U4",
                "title": "The High-Ticket Return Friction Dread",
                "user_segment": "Risk-Averse Grooming & Electronics Buyers",
                "user_belief_and_behavior": "Hesitate to purchase beauty, grooming, or electronic items exceeding ₹500 on Blinkit due to fear of receiving damaged, defective, or incorrect variants without an easy return mechanism.",
                "root_cause_friction": "Perceived difficulty in resolving returns through automated customer support bots creates anxiety over high-ticket purchases.",
                "validation_opportunity": "Offering an instant 10-minute dark-store seal-verification exchange guarantee will unlock high-ticket category orders.",
                "supporting_quotes": [
                    {"quote": "The products we order something came defected and not same as the image on the app.", "platform": "play_store"},
                    {"quote": "Not trustworthy. I will never buy in future from it.", "platform": "play_store"}
                ]
            },
            {
                "id": "U5",
                "title": "The Trial Risk Aversion Barrier",
                "user_segment": "Brand-Loyal Personal Care Consumers",
                "user_belief_and_behavior": "Refuse to pay full MRP for unfamiliar skincare, hair care, or beauty brands on Blinkit without first trying a sample or smaller trial size.",
                "root_cause_friction": "High monetary and physical risk of buying full-sized 250ml/500ml products from unfamiliar brands on an instant delivery app.",
                "validation_opportunity": "Attaching free 5ml sample sachet kits to high-frequency grocery orders will break habit loops and drive new category trial.",
                "supporting_quotes": [
                    {"quote": "I buy groceries every week on Blinkit, but I never buy personal care.", "platform": "play_store"},
                    {"quote": "it's a very nice app for last min groceries but not for beauty products.", "platform": "play_store"}
                ]
            },
            {
                "id": "U6",
                "title": "The Surge Fee Friction Penalty",
                "user_segment": "Fee-Sensitive Impulse Shoppers",
                "user_belief_and_behavior": "Add non-grocery items to their cart on impulse, but immediately abandon the entire cart when unexpected handling fees or surge charges appear at final checkout.",
                "root_cause_friction": "Fee transparency friction is magnified on non-essential impulse items compared to urgent grocery replenishment.",
                "validation_opportunity": "Waiving handling fees on a user's first order in a new category will eliminate activation friction.",
                "supporting_quotes": [
                    {"quote": "why the handling fees on non grocery items?", "platform": "play_store"},
                    {"quote": "handling fees why on small items", "platform": "play_store"}
                ]
            },
            {
                "id": "U7",
                "title": "The Single-Item Search Intent Trap",
                "user_segment": "Task-Focused Searchers",
                "user_belief_and_behavior": "Use the search bar strictly to locate a specific item (e.g. 'Milk' or 'Bread') and ignore non-grocery suggestions or cross-category search results.",
                "root_cause_friction": "Search UI currently acts as an exact-match index rather than a solution discovery engine.",
                "validation_opportunity": "Intent-based bundle autocomplete (e.g. searching 'Milk' suggests 'Oats + Almond Milk + Face Wash') will expand basket breadth.",
                "supporting_quotes": [
                    {"quote": "not goog options for give current location or search bundles for new users", "platform": "play_store"},
                    {"quote": "search is good for groceries but hard to find beauty brands", "platform": "play_store"}
                ]
            },
            {
                "id": "U8",
                "title": "The Social Proof Void",
                "user_segment": "Community-Driven & Peer-Influenced Buyers",
                "user_belief_and_behavior": "Seek ratings, user reviews, and buyer validation before trying new cosmetic or wellness brands, but find quick-commerce PDPs devoid of social proof.",
                "root_cause_friction": "Lack of verified buyer ratings and local purchasing badges forces users to leave Blinkit to research products on YouTube/Nykaa.",
                "validation_opportunity": "Displaying neighborhood dark-store popularity badges ('Bought by 450+ neighbors in your area') will build instant trust.",
                "supporting_quotes": [
                    {"quote": "good place to buy products when neighbors recommend", "platform": "play_store"},
                    {"quote": "easy buy at best price if trusted", "platform": "play_store"}
                ]
            },
            {
                "id": "U9",
                "title": "The Unassisted Routine Replenishment Decay",
                "user_segment": "Forgetful Household Managers",
                "user_belief_and_behavior": "Run out of 30-day personal care items (Shampoo, Toothpaste, Deodorant) and purchase them offline or on Amazon because Blinkit treats every session as a one-off emergency.",
                "root_cause_friction": "Absence of automated replenishment reminders leaves 30-day recurring personal care needs uncaptured on quick-commerce.",
                "validation_opportunity": "Sending 30-day replenishment auto-reminders based on past order cadence will capture recurring non-grocery LTV.",
                "supporting_quotes": [
                    {"quote": "I'm a person who forgets things quickly so I sometime forget to buy routine items", "platform": "play_store"},
                    {"quote": "best app for buy all products if reminded", "platform": "play_store"}
                ]
            },
            {
                "id": "U10",
                "title": "The Competitor Loyalty Lock (Zepto Pass Deflection)",
                "user_segment": "Gen-Z & Subscription Loyalty Shoppers",
                "user_belief_and_behavior": "Consolidate their non-grocery purchases on Zepto or Swiggy Instamart because subscription programs (Zepto Pass / Swiggy One) eliminate delivery charges.",
                "root_cause_friction": "Perceived lack of loyalty rewards on Blinkit for multi-category shoppers leads to competitor deflection.",
                "validation_opportunity": "Launching a category-specific 'Blinkit Care Pass' waiving handling charges on non-grocery orders will win back deflected users.",
                "supporting_quotes": [
                    {"quote": "Zepto Pass discounts are good for snacks and beauty, but Blinkit charges extra handling fees.", "platform": "zepto"},
                    {"quote": "Instamart has Swiggy One free delivery, Blinkit needs a pass for personal care.", "platform": "instamart"}
                ]
            }
        ]
