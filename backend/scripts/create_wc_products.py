"""One-time script to create all 30 products on WooCommerce store."""
import requests
from requests.auth import HTTPBasicAuth
import json
import time

WC_URL = "https://checkout.redpep.shop"
WC_KEY = "ck_d2a21333dc480191f214eb78ed64d8af9e8cf37e"
WC_SECRET = "cs_5fb551010ddfd1b516bde41276e144ec4c19ee4d"
AUTH = HTTPBasicAuth(WC_KEY, WC_SECRET)

# All products from products.js
products = [
    # Individual products (have single + bulk pricing)
    {"sku": "glp3-10mg", "name": "GLP-3 10mg", "price": "60", "desc": "A triple agonist peptide targeting GLP-1, GIP, and glucagon receptors, studied for obesity management.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/2e2aives_image%20%2819%29.jpg"},
    {"sku": "glp3-20mg", "name": "GLP-3 20mg", "price": "80", "desc": "A triple agonist peptide targeting GLP-1, GIP, and glucagon receptors, studied for obesity management.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/yc7404pv_image%20%2818%29.jpg"},
    {"sku": "bpc157-10mg", "name": "BPC-157 10mg", "price": "40", "desc": "A gastric juice-derived peptide with regenerative properties.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/gu5g8ejx_image%20%2810%29.jpg"},
    {"sku": "motsc-10mg", "name": "MOTS-C 10mg", "price": "40", "desc": "A mitochondrial-derived peptide regulating metabolism.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/lqiksh6t_image%20%2831%29.jpg"},
    {"sku": "tesa-10mg", "name": "Tesamorelin 10mg", "price": "40", "desc": "A growth hormone-releasing factor analog.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/6huzz8sq_image%20%2837%29.jpg"},
    {"sku": "5am1q-50mg", "name": "5-Amino-1MQ 50mg", "price": "100", "desc": "An NNMT inhibitor promoting fat metabolism.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/9mgg10a4_image%20%288%29.jpg"},
    {"sku": "pinealon-10mg", "name": "Pinealon 10mg", "price": "40", "desc": "A pineal gland-derived tripeptide with neuroprotective effects.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ikc0mli0_image%20%2830%29.jpg"},
    {"sku": "bpc-tb-combo", "name": "BPC-157 + TB-500 10mg + 10mg", "price": "120", "desc": "A combo peptide for tissue repair.", "cat": "Blend", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/6ogw0ukm_image%20%2811%29.jpg"},
    {"sku": "ghkcu-100mg", "name": "GHK-Cu 100mg", "price": "75", "desc": "A copper-binding tripeptide for regeneration.", "cat": "Copper Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/1u0i40mh_image%20%2813%29.jpg"},
    {"sku": "bac-water", "name": "Bacteriostatic Water 10ml", "price": "10", "desc": "Sterile water with benzyl alcohol preservative for peptide reconstitution.", "cat": "Supply", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/6lclzor1_image%20%289%29.jpg"},
    # Bulk-only products
    {"sku": "glp1-10mg-bulk", "name": "GLP-1 10mg (Bulk 10-pack)", "price": "300", "desc": "A peptide mimicking glucagon-like peptide-1, researched for metabolic disorders.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/u3f1w1dg_image%20%2821%29.jpg"},
    {"sku": "glp2-20mg-bulk", "name": "GLP-2 20mg (Bulk 10-pack)", "price": "500", "desc": "A gut-derived peptide promoting intestinal growth.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/mwrz6t33_image%20%2820%29.jpg"},
    {"sku": "tb500-10mg-bulk", "name": "TB-500 10mg (Bulk 10-pack)", "price": "300", "desc": "A thymosin beta-4 fragment promoting healing.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/1a4on0m3_image%20%2834%29.jpg"},
    {"sku": "igf-1mg-bulk", "name": "IGF 1mg (Bulk 10-pack)", "price": "400", "desc": "Insulin-like growth factor peptide for growth regulation.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/lgf54mue_image%20%2826%29.jpg"},
    {"sku": "cagrilintide-10mg-bulk", "name": "Cagrilintide 10mg (Bulk 10-pack)", "price": "400", "desc": "An amylin analog for weight management.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/yca0ybh1_image%20%2816%29.jpg"},
    {"sku": "nad-500mg-bulk", "name": "NAD+ 500mg (Bulk 10-pack)", "price": "200", "desc": "A coenzyme precursor peptide for cellular energy.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/t6mzzn3c_image%20%2836%29.jpg"},
    {"sku": "glow70-70mg-bulk", "name": "Glow70 70mg (Bulk 10-pack)", "price": "500", "desc": "A peptide blend for skin regeneration.", "cat": "Blend", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/pcu3thco_image%20%2812%29.jpg"},
    {"sku": "klow80-80mg-bulk", "name": "Klow80 80mg (Bulk 10-pack)", "price": "600", "desc": "A multi-peptide blend for inflammation control.", "cat": "Blend", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/g4ya0wbt_image%20%2824%29.jpg"},
    {"sku": "aod9604-5mg-bulk", "name": "AOD-9604 5mg (Bulk 10-pack)", "price": "250", "desc": "A growth hormone fragment for fat metabolism.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/j8480zwe_image%20%287%29.jpg"},
    {"sku": "ipamorelin-5mg-bulk", "name": "Ipamorelin 5mg (Bulk 10-pack)", "price": "150", "desc": "A growth hormone secretagogue.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/kbysizst_image%20%2825%29.jpg"},
    {"sku": "ss31-10mg-bulk", "name": "SS-31 10mg (Bulk 10-pack)", "price": "300", "desc": "A mitochondrial-targeted peptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/zlcnzvch_image%20%2833%29.jpg"},
    {"sku": "dsip-10mg-bulk", "name": "DSIP 10mg (Bulk 10-pack)", "price": "220", "desc": "Delta sleep-inducing peptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/dzzra8ue_image%20%2815%29.jpg"},
    {"sku": "kpv-10mg-bulk", "name": "KPV 10mg (Bulk 10-pack)", "price": "220", "desc": "An anti-inflammatory tripeptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ykdxmxcl_image%20%2823%29.jpg"},
    {"sku": "epit-10mg-bulk", "name": "Epitalon 10mg (Bulk 10-pack)", "price": "220", "desc": "A pineal tetrapeptide for longevity.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/oabvx18u_image%20%2814%29.jpg"},
    {"sku": "pt141-10mg-bulk", "name": "PT-141 10mg (Bulk 10-pack)", "price": "220", "desc": "A melanocortin agonist for sexual function.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/spwzoesw_image%20%2829%29.jpg"},
    {"sku": "semax-10mg-bulk", "name": "Semax 10mg (Bulk 10-pack)", "price": "220", "desc": "A neuroprotective heptapeptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/5ujbxd32_image%20%2827%29.jpg"},
    {"sku": "selank-10mg-bulk", "name": "Selank 10mg (Bulk 10-pack)", "price": "220", "desc": "An anxiolytic heptapeptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/diuffcnf_image%20%2828%29.jpg"},
    {"sku": "mt2-10mg-bulk", "name": "Melanotan 2 10mg (Bulk 10-pack)", "price": "180", "desc": "A melanocortin agonist for tanning.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/32f3ttqj_image%20%2822%29.jpg"},
    {"sku": "glutathione-750mcg-bulk", "name": "Glutathione 750mcg (Bulk 10-pack)", "price": "120", "desc": "An antioxidant tripeptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ep6ai64y_image%20%2817%29.jpg"},
    {"sku": "sermorelin-10mg-bulk", "name": "Sermorelin 10mg (Bulk 10-pack)", "price": "300", "desc": "A growth hormone-releasing peptide.", "cat": "Peptide", "img": "https://customer-assets.emergentagent.com/job_b150544a-01a3-40a5-8b02-f7834ba44fb1/artifacts/ho4zt7f7_image%20%2832%29.jpg"},
]

# First get existing categories
resp = requests.get(f"{WC_URL}/wp-json/wc/v3/products/categories?per_page=50", auth=AUTH)
existing_cats = {c["name"]: c["id"] for c in resp.json()} if resp.status_code == 200 else {}
print(f"Existing categories: {existing_cats}")

# Create missing categories
needed_cats = set(p["cat"] for p in products)
for cat_name in needed_cats:
    if cat_name not in existing_cats:
        resp = requests.post(
            f"{WC_URL}/wp-json/wc/v3/products/categories",
            json={"name": cat_name},
            auth=AUTH,
        )
        if resp.status_code in (200, 201):
            existing_cats[cat_name] = resp.json()["id"]
            print(f"Created category: {cat_name} (ID: {existing_cats[cat_name]})")
        else:
            print(f"Failed to create category {cat_name}: {resp.text[:200]}")

print(f"\nAll categories: {existing_cats}")
print(f"\nCreating {len(products)} products...\n")

created = 0
failed = 0
wc_product_map = {}

for p in products:
    cat_id = existing_cats.get(p["cat"])
    data = {
        "name": p["name"],
        "type": "simple",
        "regular_price": p["price"],
        "description": p["desc"],
        "short_description": p["desc"][:100],
        "sku": p["sku"],
        "manage_stock": False,
        "status": "publish",
        "catalog_visibility": "visible",
        "images": [{"src": p["img"]}] if p.get("img") else [],
    }
    if cat_id:
        data["categories"] = [{"id": cat_id}]

    resp = requests.post(f"{WC_URL}/wp-json/wc/v3/products", json=data, auth=AUTH, timeout=30)
    if resp.status_code in (200, 201):
        wc_id = resp.json()["id"]
        wc_product_map[p["sku"]] = wc_id
        created += 1
        print(f"  [{created:>2}] Created: {p['name']} (WC ID: {wc_id})")
    else:
        failed += 1
        err = resp.json().get("message", resp.text[:200]) if resp.status_code != 500 else resp.text[:200]
        print(f"  [FAIL] {p['name']}: {err}")
    time.sleep(0.5)  # Rate limiting

print(f"\n{'='*50}")
print(f"Created: {created} | Failed: {failed}")
print(f"\nProduct ID Map (save for backend):")
print(json.dumps(wc_product_map, indent=2))
