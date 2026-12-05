import json
import sys
from django.conf import settings
from django.core.management import execute_from_command_line
from django.http import HttpResponse
from django.template import Context, Template
from django.urls import path

settings.configure(
    DEBUG=True,
    ROOT_URLCONF=__name__,
    SECRET_KEY="super-secret-key-for-secret-auction",
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
        }
    ],
)


def parse_bids(raw_json):
    if not raw_json:
        return []
    try:
        data = json.loads(raw_json)
        if isinstance(data, list):
            return [
                {"name": str(item["name"]), "amount": float(item["amount"])}
                for item in data
                if isinstance(item, dict) and "name" in item and "amount" in item
            ]
    except (ValueError, TypeError):
        pass
    return []


def auction_view(request):
    bids = []
    winner = None
    auction_closed = False
    message = "Enter bidder name and bid amount to place a secret bid."
    msg_type = "info"

    if request.method == "POST":
        action = request.POST.get("action", "add")
        bids = parse_bids(request.POST.get("bids_json", "[]"))

        if action == "reset":
            bids = []
            winner = None
            auction_closed = False
            message = "New auction started! Place the first bid."
            msg_type = "info"
        elif action == "finish":
            auction_closed = True
            if bids:
                winner = max(bids, key=lambda b: b["amount"])
                message = f"Winner is {winner['name']} with a bid of ₹{winner['amount']:.2f}!"
                msg_type = "win"
            else:
                message = "Auction closed with no bids placed."
                msg_type = "warn"
        else:
            name = request.POST.get("bidder_name", "").strip()
            amount_raw = request.POST.get("bid_amount", "").strip()
            if not name:
                message = "Please enter a bidder name."
                msg_type = "warn"
            else:
                try:
                    amount = float(amount_raw)
                    if amount <= 0:
                        message = "Bid amount must be greater than 0."
                        msg_type = "warn"
                    else:
                        bids.append({"name": name, "amount": amount})
                        message = f"Secret bid recorded for {name}. Add another bidder or finish auction."
                        msg_type = "win"
                except ValueError:
                    message = "Please enter a valid bid number."
                    msg_type = "warn"

    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Secret Auction - Django</title>
        <style>
            body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; text-align: center; margin-top: 55px; }
            .box { display: inline-block; background: #1e293b; padding: 34px; border-radius: 14px; width: 450px; box-shadow: 0 8px 25px rgba(0,0,0,0.45); border: 1px solid #334155; }
            h2 { color: #fbbf24; margin-top: 0; }
            .count { color: #cbd5e1; font-size: 14px; margin-bottom: 14px; }
            input { width: 90%; padding: 11px; margin: 8px 0; border-radius: 7px; border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 15px; }
            button { padding: 11px 18px; margin: 10px 4px 0 4px; border: none; border-radius: 8px; font-size: 15px; font-weight: bold; cursor: pointer; }
            .btn-add { background: #10b981; color: #052e16; }
            .btn-add:hover { background: #34d399; }
            .btn-finish { background: #f59e0b; color: #1c1917; }
            .btn-finish:hover { background: #fbbf24; }
            .btn-reset { background: #38bdf8; color: #082f49; }
            .btn-reset:hover { background: #7dd3fc; }
            .winner-card { margin-top: 20px; padding: 16px; background: #064e3b; border: 1px solid #10b981; border-radius: 8px; color: #ecfdf5; }
            .msg { margin-top: 18px; padding: 12px; border-radius: 8px; font-size: 14px; font-weight: bold; }
            .info { background: rgba(56, 189, 248, 0.2); color: #bae6fd; }
            .win { background: rgba(16, 185, 129, 0.25); color: #6ee7b7; }
            .warn { background: rgba(245, 158, 11, 0.25); color: #fcd34d; }
        </style>
    </head>
    <body>
        <div class="box">
            <h2>🔨 Secret Auction</h2>
            <div class="count">Total Bids Placed: <strong>{{ bids_count }}</strong></div>

            <form method="POST">
                {% csrf_token %}
                <input type="hidden" name="bids_json" value="{{ bids_json }}">

                {% if not auction_closed %}
                    <input type="text" name="bidder_name" placeholder="Bidder Name" autofocus>
                    <input type="number" step="0.01" name="bid_amount" placeholder="Bid Amount (e.g. 500)">
                    <div>
                        <button type="submit" name="action" value="add" class="btn-add">Place Secret Bid</button>
                        <button type="submit" name="action" value="finish" class="btn-finish">Declare Winner</button>
                    </div>
                {% else %}
                    <button type="submit" name="action" value="reset" class="btn-reset">Start New Auction</button>
                {% endif %}
            </form>

            {% if winner %}
                <div class="winner-card">
                    <div>🏆 Highest Bidder: <strong>{{ winner.name }}</strong></div>
                    <div>Winning Bid: <strong>₹{{ winner.amount }}</strong></div>
                </div>
            {% endif %}

            <div class="msg {{ msg_type }}">{{ message }}</div>
        </div>
    </body>
    </html>
    """
    t = Template(html_content)
    c = Context({
        "bids_json": json.dumps(bids),
        "bids_count": len(bids),
        "winner": winner,
        "auction_closed": auction_closed,
        "message": message,
        "msg_type": msg_type,
        "request": request,
    })
    return HttpResponse(t.render(c))


urlpatterns = [
    path("", auction_view),
]

if __name__ == "__main__":
    execute_from_command_line([sys.argv[0], "runserver"])