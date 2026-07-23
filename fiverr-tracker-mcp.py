#!/usr/bin/env python3
"""
Fiverr Personal Gig Stats Tracker MCP
A local Model Context Protocol server for tracking your Fiverr gig statistics.
No external API required - stores data locally in JSON format.
"""

import json
import os
from datetime import datetime
from pathlib import Path
import subprocess
import sys

# MCP Server implementation
from typing import Any, Optional

class FiverrTrackerMCP:
    def __init__(self, data_file: str = "fiverr_stats.json"):
        self.data_file = data_file
        self.data = self.load_data()
    
    def load_data(self) -> dict:
        """Load stats from local JSON file"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                return json.load(f)
        return {
            "gigs": {},
            "earnings": [],
            "orders": [],
            "notes": []
        }
    
    def save_data(self) -> None:
        """Save stats to local JSON file"""
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def add_gig(self, gig_id: str, title: str, category: str, price: float, status: str = "active") -> dict:
        """Add a new gig to track"""
        self.data["gigs"][gig_id] = {
            "title": title,
            "category": category,
            "price": price,
            "status": status,
            "created_date": datetime.now().isoformat(),
            "impressions": 0,
            "clicks": 0,
            "orders": 0,
            "rating": 0,
            "reviews": 0
        }
        self.save_data()
        return {"success": True, "message": f"Gig '{title}' added successfully", "gig_id": gig_id}
    
    def update_gig_stats(self, gig_id: str, impressions: int = None, clicks: int = None, 
                         orders: int = None, rating: float = None, reviews: int = None) -> dict:
        """Update stats for a specific gig"""
        if gig_id not in self.data["gigs"]:
            return {"success": False, "error": f"Gig '{gig_id}' not found"}
        
        gig = self.data["gigs"][gig_id]
        if impressions is not None:
            gig["impressions"] = impressions
        if clicks is not None:
            gig["clicks"] = clicks
        if orders is not None:
            gig["orders"] = orders
        if rating is not None:
            gig["rating"] = rating
        if reviews is not None:
            gig["reviews"] = reviews
        
        self.save_data()
        return {"success": True, "message": f"Gig '{gig_id}' stats updated", "updated_gig": gig}
    
    def log_earning(self, amount: float, gig_id: str, order_id: str, notes: str = "") -> dict:
        """Log an earnings entry"""
        earning = {
            "timestamp": datetime.now().isoformat(),
            "amount": amount,
            "gig_id": gig_id,
            "order_id": order_id,
            "notes": notes
        }
        self.data["earnings"].append(earning)
        self.save_data()
        return {"success": True, "message": "Earning logged", "earning": earning}
    
    def log_order(self, order_id: str, gig_id: str, buyer: str, amount: float, status: str = "pending") -> dict:
        """Log a new order"""
        order = {
            "timestamp": datetime.now().isoformat(),
            "order_id": order_id,
            "gig_id": gig_id,
            "buyer": buyer,
            "amount": amount,
            "status": status,
            "notes": ""
        }
        self.data["orders"].append(order)
        self.save_data()
        return {"success": True, "message": "Order logged", "order": order}
    
    def get_gig_stats(self, gig_id: Optional[str] = None) -> dict:
        """Get stats for one or all gigs"""
        if gig_id:
            if gig_id not in self.data["gigs"]:
                return {"success": False, "error": f"Gig '{gig_id}' not found"}
            return {"success": True, "gig": self.data["gigs"][gig_id]}
        return {"success": True, "gigs": self.data["gigs"]}
    
    def get_earnings_summary(self, days: int = 30) -> dict:
        """Get earnings summary for the last N days"""
        cutoff_date = datetime.now().timestamp() - (days * 86400)
        recent_earnings = [
            e for e in self.data["earnings"]
            if datetime.fromisoformat(e["timestamp"]).timestamp() > cutoff_date
        ]
        total = sum(e["amount"] for e in recent_earnings)
        return {
            "success": True,
            "period_days": days,
            "total_earnings": total,
            "transaction_count": len(recent_earnings),
            "transactions": recent_earnings
        }
    
    def get_dashboard(self) -> dict:
        """Get a complete dashboard view"""
        total_gigs = len(self.data["gigs"])
        total_impressions = sum(g.get("impressions", 0) for g in self.data["gigs"].values())
        total_clicks = sum(g.get("clicks", 0) for g in self.data["gigs"].values())
        total_orders = sum(g.get("orders", 0) for g in self.data["gigs"].values())
        total_earnings = sum(e["amount"] for e in self.data["earnings"])
        avg_rating = sum(g.get("rating", 0) for g in self.data["gigs"].values()) / max(total_gigs, 1)
        
        return {
            "success": True,
            "dashboard": {
                "total_gigs": total_gigs,
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "click_through_rate": f"{(total_clicks / max(total_impressions, 1) * 100):.2f}%",
                "total_orders": total_orders,
                "total_earnings": f"${total_earnings:.2f}",
                "average_rating": f"{avg_rating:.2f}",
                "pending_orders": len([o for o in self.data["orders"] if o["status"] == "pending"]),
                "active_gigs": len([g for g in self.data["gigs"].values() if g["status"] == "active"])
            }
        }
    
    def add_note(self, content: str, gig_id: Optional[str] = None) -> dict:
        """Add a note about your gigs or business"""
        note = {
            "timestamp": datetime.now().isoformat(),
            "content": content,
            "gig_id": gig_id
        }
        self.data["notes"].append(note)
        self.save_data()
        return {"success": True, "message": "Note added", "note": note}
    
    def list_orders(self, status: Optional[str] = None) -> dict:
        """List all orders, optionally filtered by status"""
        orders = self.data["orders"]
        if status:
            orders = [o for o in orders if o["status"] == status]
        return {"success": True, "count": len(orders), "orders": orders}
    
    def delete_gig(self, gig_id: str) -> dict:
        """Delete a gig from tracking"""
        if gig_id not in self.data["gigs"]:
            return {"success": False, "error": f"Gig '{gig_id}' not found"}
        
        del self.data["gigs"][gig_id]
        self.save_data()
        return {"success": True, "message": f"Gig '{gig_id}' deleted"}


# MCP Protocol Handler
def handle_request(tracker: FiverrTrackerMCP, tool_name: str, arguments: dict) -> str:
    """Route tool calls to tracker methods"""
    
    if tool_name == "add_gig":
        result = tracker.add_gig(
            arguments.get("gig_id"),
            arguments.get("title"),
            arguments.get("category"),
            arguments.get("price"),
            arguments.get("status", "active")
        )
    
    elif tool_name == "update_gig_stats":
        result = tracker.update_gig_stats(
            arguments.get("gig_id"),
            arguments.get("impressions"),
            arguments.get("clicks"),
            arguments.get("orders"),
            arguments.get("rating"),
            arguments.get("reviews")
        )
    
    elif tool_name == "log_earning":
        result = tracker.log_earning(
            arguments.get("amount"),
            arguments.get("gig_id"),
            arguments.get("order_id"),
            arguments.get("notes", "")
        )
    
    elif tool_name == "log_order":
        result = tracker.log_order(
            arguments.get("order_id"),
            arguments.get("gig_id"),
            arguments.get("buyer"),
            arguments.get("amount"),
            arguments.get("status", "pending")
        )
    
    elif tool_name == "get_gig_stats":
        result = tracker.get_gig_stats(arguments.get("gig_id"))
    
    elif tool_name == "get_earnings_summary":
        result = tracker.get_earnings_summary(arguments.get("days", 30))
    
    elif tool_name == "get_dashboard":
        result = tracker.get_dashboard()
    
    elif tool_name == "add_note":
        result = tracker.add_note(
            arguments.get("content"),
            arguments.get("gig_id")
        )
    
    elif tool_name == "list_orders":
        result = tracker.list_orders(arguments.get("status"))
    
    elif tool_name == "delete_gig":
        result = tracker.delete_gig(arguments.get("gig_id"))
    
    else:
        result = {"success": False, "error": f"Unknown tool: {tool_name}"}
    
    return json.dumps(result, indent=2)


def get_mcp_tools_definition() -> dict:
    """Return MCP tools definition"""
    return {
        "tools": [
            {
                "name": "add_gig",
                "description": "Add a new gig to track",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "gig_id": {"type": "string", "description": "Unique identifier for the gig"},
                        "title": {"type": "string", "description": "Gig title/name"},
                        "category": {"type": "string", "description": "Gig category (e.g., 'Writing', 'Design', 'Programming')"},
                        "price": {"type": "number", "description": "Starting price for the gig"},
                        "status": {"type": "string", "description": "Status (active/paused/inactive)", "default": "active"}
                    },
                    "required": ["gig_id", "title", "category", "price"]
                }
            },
            {
                "name": "update_gig_stats",
                "description": "Update statistics for a specific gig",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "gig_id": {"type": "string", "description": "Gig identifier"},
                        "impressions": {"type": "integer", "description": "Number of impressions"},
                        "clicks": {"type": "integer", "description": "Number of clicks"},
                        "orders": {"type": "integer", "description": "Number of orders"},
                        "rating": {"type": "number", "description": "Average rating (0-5)"},
                        "reviews": {"type": "integer", "description": "Number of reviews"}
                    },
                    "required": ["gig_id"]
                }
            },
            {
                "name": "log_earning",
                "description": "Log an earning/payment",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "amount": {"type": "number", "description": "Earnings amount"},
                        "gig_id": {"type": "string", "description": "Associated gig ID"},
                        "order_id": {"type": "string", "description": "Order/payment ID"},
                        "notes": {"type": "string", "description": "Optional notes"}
                    },
                    "required": ["amount", "gig_id", "order_id"]
                }
            },
            {
                "name": "log_order",
                "description": "Log a new order",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "order_id": {"type": "string", "description": "Order ID"},
                        "gig_id": {"type": "string", "description": "Associated gig ID"},
                        "buyer": {"type": "string", "description": "Buyer name/username"},
                        "amount": {"type": "number", "description": "Order amount"},
                        "status": {"type": "string", "description": "Order status (pending/in_progress/completed/delivered)", "default": "pending"}
                    },
                    "required": ["order_id", "gig_id", "buyer", "amount"]
                }
            },
            {
                "name": "get_gig_stats",
                "description": "Get statistics for one or all gigs",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "gig_id": {"type": "string", "description": "Optional specific gig ID (omit for all gigs)"}
                    }
                }
            },
            {
                "name": "get_earnings_summary",
                "description": "Get earnings summary for the last N days",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "days": {"type": "integer", "description": "Number of days to look back", "default": 30}
                    }
                }
            },
            {
                "name": "get_dashboard",
                "description": "Get complete dashboard overview of all stats",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "add_note",
                "description": "Add a note about your business or specific gig",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "Note content"},
                        "gig_id": {"type": "string", "description": "Optional associated gig ID"}
                    },
                    "required": ["content"]
                }
            },
            {
                "name": "list_orders",
                "description": "List all orders, optionally filtered by status",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "description": "Optional status filter (pending/in_progress/completed/delivered)"}
                    }
                }
            },
            {
                "name": "delete_gig",
                "description": "Delete a gig from tracking",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "gig_id": {"type": "string", "description": "Gig ID to delete"}
                    },
                    "required": ["gig_id"]
                }
            }
        ]
    }


if __name__ == "__main__":
    # Initialize tracker
    tracker = FiverrTrackerMCP()
    
    # Print MCP tools definition for Claude
    print(json.dumps(get_mcp_tools_definition(), indent=2))