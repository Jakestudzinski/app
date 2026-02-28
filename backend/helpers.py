from database import db
import uuid
from datetime import datetime, timezone, timedelta

FREE_SHIPPING_THRESHOLD = 200

DEFAULT_TIERS = [
    {"name": "Bronze", "minPoints": 0, "multiplier": 1.0, "color": "#CD7F32", "perks": ["Earn 1 point per $1 spent", "Access to member-only promos"]},
    {"name": "Silver", "minPoints": 500, "multiplier": 1.25, "color": "#C0C0C0", "perks": ["1.25x point multiplier on all purchases", "All Bronze perks"]},
    {"name": "Gold", "minPoints": 2000, "multiplier": 1.5, "color": "#FFD700", "perks": ["1.5x point multiplier on all purchases", "Price Match Guarantee access", "Priority customer support", "All Silver perks"]},
    {"name": "Platinum", "minPoints": 5000, "multiplier": 2.0, "color": "#E5E4E2", "perks": ["2x point multiplier on all purchases", "Price Match Guarantee access", "Expedited packaging", "Exclusive Platinum-only offers", "All Gold perks"]},
]


def get_customer_tier(lifetime_points: int, tiers=None):
    tiers = tiers or DEFAULT_TIERS
    current = tiers[0]
    for t in tiers:
        if lifetime_points >= t["minPoints"]:
            current = t
    return current


async def get_loyalty_settings():
    settings = await db.app_settings.find_one({"key": "loyalty_config"}, {"_id": 0})
    defaults = {"pointsPerDollar": 1.0, "redemptionRate": 100.0, "minRedemption": 100, "enabled": True, "tiers": DEFAULT_TIERS}
    if not settings:
        return defaults
    config = settings.get("config", defaults)
    if "tiers" not in config:
        config["tiers"] = DEFAULT_TIERS
    else:
        default_perks_map = {t["name"]: t.get("perks", []) for t in DEFAULT_TIERS}
        for tier in config["tiers"]:
            if "perks" not in tier:
                tier["perks"] = default_perks_map.get(tier["name"], [])
    return config


async def award_loyalty_points(email: str, order_id: str, order_total: float):
    config = await get_loyalty_settings()
    if not config.get("enabled", True):
        return 0
    customer = await db.customers.find_one({"email": email}, {"_id": 0})
    lifetime = customer.get("lifetimePoints", customer.get("loyaltyPoints", 0)) if customer else 0
    tier = get_customer_tier(lifetime, config.get("tiers", DEFAULT_TIERS))
    multiplier = tier.get("multiplier", 1.0)
    base_points = int(order_total * config.get("pointsPerDollar", 1.0))
    points = int(base_points * multiplier)
    if points <= 0:
        return 0
    tx = {
        "id": str(uuid.uuid4()),
        "email": email,
        "type": "earn",
        "points": points,
        "orderId": order_id,
        "note": f"Earned from order {order_id} ({tier['name']} {multiplier}x)",
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    await db.loyalty_transactions.insert_one(tx)
    await db.customers.update_one({"email": email}, {"$inc": {"loyaltyPoints": points, "lifetimePoints": points}})
    return points


# --- Contest Cycle ---

CONTEST_START = datetime(2026, 3, 1, tzinfo=timezone.utc)
CONTEST_CYCLE_DAYS = 90


def get_current_contest_cycle():
    now = datetime.now(timezone.utc)
    if now < CONTEST_START:
        cycle_start = CONTEST_START
        cycle_end = CONTEST_START + timedelta(days=CONTEST_CYCLE_DAYS)
        cycle_num = 1
    else:
        days_since = (now - CONTEST_START).days
        cycle_num = (days_since // CONTEST_CYCLE_DAYS) + 1
        cycle_start = CONTEST_START + timedelta(days=(cycle_num - 1) * CONTEST_CYCLE_DAYS)
        cycle_end = cycle_start + timedelta(days=CONTEST_CYCLE_DAYS)
    cycle_id = f"cycle-{cycle_start.strftime('%Y%m%d')}"
    return {
        "cycleId": cycle_id,
        "cycleNumber": cycle_num,
        "startDate": cycle_start.isoformat(),
        "endDate": cycle_end.isoformat(),
        "daysRemaining": max(0, (cycle_end - now).days),
        "year": cycle_start.year,
    }


# --- Pay Period ---

def get_pay_period(dt=None):
    """Returns (start_date_str, end_date_str, label) for the current pay period."""
    dt = dt or datetime.now(timezone.utc)
    if dt.day <= 15:
        start = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = dt.replace(day=15, hour=23, minute=59, second=59, microsecond=0)
        label = f"{dt.strftime('%b')} 1-15"
    else:
        import calendar
        last_day = calendar.monthrange(dt.year, dt.month)[1]
        start = dt.replace(day=16, hour=0, minute=0, second=0, microsecond=0)
        end = dt.replace(day=last_day, hour=23, minute=59, second=59, microsecond=0)
        label = f"{dt.strftime('%b')} 16-{last_day}"
    return start.isoformat(), end.isoformat(), label
