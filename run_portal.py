"""
FinSight360 - One-Click Launcher
Runs the Credit Officer Portal Web Dashboard
"""
import sys
import os
import uvicorn

if __name__ == "__main__":
    print("=" * 70)
    print(" FinSight360: Explainable Multi-Agent AI Credit Appraisal Engine")
    print(" B.Tech IT Major Project (BIT-753) Prototype")
    print("=" * 70)
    print("\nStarting local server...")
    print("Open your browser and navigate to: http://127.0.0.1:8000\n")
    uvicorn.run("finsight360.app:app", host="127.0.0.1", port=8000, reload=True)
