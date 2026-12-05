"""
download_tehran.py
-----------------
دانلود نقشه تهران با روش مطمئن
"""

import osmnx as ox
import os
import time

print("🚀 شروع دانلود نقشه تهران...")
print("⏱️ این عمل ۲ تا ۵ دقیقه طول میکشه...")

try:
    # تنظیمات
    os.makedirs("data", exist_ok=True)

    # دانلود با پارامترهای سبک‌تر
    print("📥 در حال دریافت داده از OpenStreetMap...")

    graph = ox.graph_from_place(
        "Tehran, Iran",
        network_type="drive",
        simplify=True,
        truncate_by_edge=True
    )

    # ذخیره
    print("💾 در حال ذخیره فایل...")
    ox.save_graphml(graph, "data/tehran.graphml")

    print("\n✅ نقشه تهران دانلود شد!")
    print(f"📊 گره‌ها: {len(graph.nodes)}")
    print(f"📊 یال‌ها: {len(graph.edges)}")

except Exception as e:
    print(f"\n❌ خطا: {str(e)}")
    print("\n🔄 روش جایگزین: دانلود با مرزهای کوچکتر")

    try:
        # روش دوم: با محدوده جغرافیایی خاص
        north, south, east, west = 35.85, 35.55, 51.55, 51.15

        graph = ox.graph_from_bbox(
            north=north,
            south=south,
            east=east,
            west=west,
            network_type="drive",
            simplify=True
        )

        ox.save_graphml(graph, "data/tehran.graphml")

        print("\n✅ نقشه تهران با روش دوم دانلود شد!")
        print(f"📊 گره‌ها: {len(graph.nodes)}")
        print(f"📊 یال‌ها: {len(graph.edges)}")

    except Exception as e2:
        print(f"\n❌ باز هم خطا: {str(e2)}")
        print("\n💡 اگر اینترنت داری، مشکل از کتابخونه‌ست.")
        print("   این دستور رو توی ترمینال اجرا کن:")
        print("   pip install --upgrade osmnx networkx")