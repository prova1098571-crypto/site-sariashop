from flask import Flask, render_template_string, request, redirect, url_for, session, flash
import sqlite3
import random
import string

app = Flask(__name__)
app.secret_key = "saria_ultimate_secret_123"

DB_NAME = "saria_shop_ultimate.db"

# --- تنظیمات دیتابیس ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # جدول سفارش‌ها
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            track_code TEXT UNIQUE,
            plan TEXT,
            name TEXT,
            family TEXT,
            phone TEXT,
            status TEXT DEFAULT 'در حال انجام',
            discount_code TEXT,
            final_price TEXT
        )
    ''')
    
    # جدول تنظیمات (رمز ادمین)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    cursor.execute("SELECT value FROM settings WHERE key='admin_password'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO settings (key, value) VALUES ('admin_password', '1234')")
        
    # جدول تیکت‌های پشتیبانی (چت دوطرفه)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT,
            name TEXT,
            sender TEXT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

init_db()

# --- قالب اصلی سایت (طراحی مدرن) ---
def render_page(content):
    return render_template_string(f"""
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ساریا شاپ | Saria Shop</title>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700&display=swap');
            body {{
                font-family: 'Vazirmatn', Tahoma, sans-serif;
                background: linear-gradient(135deg, #1e130c, #9a8478);
                color: #fff;
                margin: 0;
                padding: 0;
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                align-items: center;
            }}
            .container {{
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 30px;
                margin: 40px auto;
                width: 90%;
                max-width: 700px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.5);
                border: 1px solid rgba(255,255,255,0.2);
                text-align: center;
            }}
            h1, h2, h3 {{ color: #ffb347; text-shadow: 0 2px 5px rgba(0,0,0,0.5); }}
            .btn {{
                display: inline-block;
                padding: 12px 25px;
                margin: 10px;
                border-radius: 30px;
                text-decoration: none;
                color: #fff;
                font-weight: bold;
                transition: all 0.3s ease;
                border: none;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(0,0,0,0.3);
            }}
            .btn:hover {{ transform: translateY(-3px); box-shadow: 0 6px 20px rgba(0,0,0,0.4); }}
            .btn-primary {{ background: linear-gradient(45deg, #ff7e5f, #feb47b); }}
            .btn-success {{ background: linear-gradient(45deg, #11998e, #38ef7d); }}
            .btn-danger {{ background: linear-gradient(45deg, #cb2d3e, #ef473a); }}
            .btn-info {{ background: linear-gradient(45deg, #2193b0, #6dd5ed); }}
            
            input[type="text"], input[type="password"], textarea {{
                width: 80%;
                padding: 12px;
                margin: 10px 0;
                border-radius: 10px;
                border: none;
                background: rgba(255,255,255,0.2);
                color: #fff;
                font-family: inherit;
            }}
            input::placeholder {{ color: #ddd; }}
            
            .card-box {{
                background: rgba(0,0,0,0.5);
                padding: 15px;
                border-radius: 10px;
                margin: 15px 0;
                font-family: monospace;
                font-size: 18px;
                letter-spacing: 2px;
            }}
            
            /* استایل بسته‌های خرید */
            .shop-grid {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 15px; margin-top: 20px; }}
            .shop-card {{
                background: rgba(255,255,255,0.05);
                border: 1px solid rgba(255,255,255,0.2);
                border-radius: 15px;
                padding: 20px;
                width: 200px;
                text-align: center;
                transition: 0.3s;
            }}
            .shop-card:hover {{ transform: scale(1.05); background: rgba(255,255,255,0.1); }}
            .shop-card img {{ width: 80px; height: 80px; margin-bottom: 10px; }}
            .shop-price {{ font-size: 20px; color: #38ef7d; font-weight: bold; }}

            /* استایل سفارش‌ها و تیکت‌ها */
            .item-box {{
                background: rgba(0,0,0,0.4);
                padding: 15px;
                border-radius: 10px;
                margin-bottom: 10px;
                text-align: right;
                border-right: 4px solid #ffb347;
            }}
            
            /* استایل چت */
            .chat-box {{
                background: rgba(0,0,0,0.3);
                border-radius: 10px;
                padding: 10px;
                max-height: 300px;
                overflow-y: auto;
                text-align: right;
                margin-bottom: 10px;
            }}
            .msg-user {{ background: #2980b9; padding: 8px 12px; border-radius: 10px; margin: 5px 0; display: inline-block; max-width: 80%; }}
            .msg-admin {{ background: #27ae60; padding: 8px 12px; border-radius: 10px; margin: 5px 0; display: inline-block; max-width: 80%; float: left; clear: both; }}
        </style>
    </head>
    <body>
        <div class="container">
            {content}
        </div>
    </body>
    </html>
    """)

# --- مسیرهای مشتری ---
@app.route("/")
def index():
    return render_page("""
    <h1>🛒 ساریا شاپ</h1>
    <p>به فروشگاه اینترنتی ساریا شاپ خوش آمدید.</p>
    <a href="/buy" class="btn btn-primary">🛍️ خرید کانفیگ</a>
    <a href="/dashboard" class="btn btn-info">👤 داشبورد و پیگیری</a>
    <a href="/support" class="btn btn-success">📞 پشتیبانی</a>
    """)

@app.route("/buy")
def buy():
    return render_page("""
    <h2>انتخاب بسته</h2>
    <div class="shop-grid">
        <div class="shop-card">
            <img src="https://cdn-icons-png.flaticon.com/512/2933/2933936.png" alt="10GB">
            <h3>۱۰ گیگ</h3>
            <p>زمان نامحدود</p>
            <p class="shop-price">۱۵۰ تومان</p>
            <a href="/invoice?plan=۱۰ گیگ&price=150" class="btn btn-primary">خرید</a>
        </div>
        <div class="shop-card">
            <img src="https://cdn-icons-png.flaticon.com/512/2933/2933936.png" alt="20GB">
            <h3>۲۰ گیگ</h3>
            <p>زمان نامحدود</p>
            <p class="shop-price">۲۵۰ تومان</p>
            <a href="/invoice?plan=۲۰ گیگ&price=250" class="btn btn-primary">خرید</a>
        </div>
        <div class="shop-card">
            <img src="https://cdn-icons-png.flaticon.com/512/2933/2933936.png" alt="100GB">
            <h3>۱۰۰ گیگ</h3>
            <p>۱ ماهه</p>
            <p class="shop-price">۴۰۰ تومان</p>
            <a href="/invoice?plan=۱۰۰ گیگ&price=400" class="btn btn-primary">خرید</a>
        </div>
        <div class="shop-card">
            <img src="https://cdn-icons-png.flaticon.com/512/2933/2933936.png" alt="200GB">
            <h3>۲۰۰ گیگ</h3>
            <p>۲ ماهه</p>
            <p class="shop-price">۵۰۰ تومان</p>
            <a href="/invoice?plan=۲۰۰ گیگ&price=500" class="btn btn-primary">خرید</a>
        </div>
    </div>
    <br><a href="/" class="btn btn-danger">بازگشت</a>
    """)

@app.route("/invoice")
def invoice():
    plan = request.args.get("plan")
    price = request.args.get("price")
    track_code = ''.join(random.choices(string.digits, k=6))
    
    return render_page(f"""
    <h2>🧾 فاکتور خرید</h2>
    <p>بسته: <strong>{plan}</strong></p>
    <p>مبلغ: <strong>{price} تومان</strong></p>
    <p>کد پیگیری: <strong>{track_code}</strong></p>
    <form action="/pay" method="GET">
        <input type="hidden" name="track" value="{track_code}">
        <input type="hidden" name="plan" value="{plan}">
        <input type="hidden" name="price" value="{price}">
        <p>کد تخفیف (اختیاری):</p>
        <input type="text" name="discount" placeholder="مثلا SARIA10">
        <button type="submit" class="btn btn-success">تایید و پرداخت</button>
    </form>
    <a href="/buy" class="btn btn-danger">لغو</a>
    """)

@app.route("/pay")
def pay():
    track_code = request.args.get("track")
    plan = request.args.get("plan")
    price = int(request.args.get("price"))
    discount = request.args.get("discount", "").upper()
    
    final_price = price
    if discount == "SARIA10":
        final_price = price - (price * 0.1)
        flash(f"کد تخفیف ۱۰٪ اعمال شد! مبلغ نهایی: {final_price} تومان", "success")
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO orders (track_code, plan, final_price, discount_code) VALUES (?, ?, ?, ?)", (track_code, plan, str(final_price), discount))
    conn.commit()
    conn.close()

    return render_page(f"""
    <h2>💳 پرداخت</h2>
    <p>مبلغ قابل پرداخت: <strong>{final_price} تومان</strong></p>
    <div class="card-box">5022291516329594</div>
    <p>به نام: اعظم باقری</p>
    <p>کد پیگیری شما: {track_code}</p>
    <a href="/register?track={track_code}" class="btn btn-success">پرداخت کردم</a>
    """)

@app.route("/register", methods=["GET", "POST"])
def register():
    track_code = request.args.get("track")
    if request.method == "POST":
        name = request.form.get("name")
        family = request.form.get("family")
        phone = request.form.get("phone")
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("UPDATE orders SET name=?, family=?, phone=? WHERE track_code=?", (name, family, phone, track_code))
        conn.commit()
        conn.close()
        
        print(f"\n[+] سفارش ثبت شد: {name} {family} - {phone} - کد: {track_code}\n")
        
        return render_page(f"""
        <h2>✅ ثبت شد</h2>
        <p>{name} {family} عزیز، سفارش شما با کد {track_code} ثبت شد.</p>
        <p>شما می‌توانید از طریق بخش داشبورد، وضعیت خود را مشاهده کنید.</p>
        <a href="/" class="btn btn-primary">بازگشت به خانه</a>
        """)
    
    return render_page(f"""
    <h2>ثبت اطلاعات</h2>
    <form method="POST">
        <input type="text" name="name" placeholder="نام" required><br>
        <input type="text" name="family" placeholder="نام خانوادگی" required><br>
        <input type="text" name="phone" placeholder="شماره تماس" required><br>
        <button type="submit" class="btn btn-success">ثبت نهایی</button>
    </form>
    """)

# --- داشبورد مشتری (نمایش سفارشات و چت) ---
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if request.method == "POST" and request.form.get("action") == "login":
        phone = request.form.get("phone")
        session["customer_phone"] = phone
        return redirect("/dashboard")

    phone = session.get("customer_phone")
    if not phone:
        return render_page("""
        <h2>👤 ورود به داشبورد</h2>
        <p>شماره موبایلی که با آن خرید کرده‌اید را وارد کنید:</p>
        <form method="POST">
            <input type="hidden" name="action" value="login">
            <input type="text" name="phone" placeholder="09..." required><br>
            <button type="submit" class="btn btn-info">ورود</button>
        </form>
        <a href="/" class="btn btn-danger">بازگشت</a>
        """)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # گرفتن سفارشات
    cursor.execute("SELECT track_code, plan, status, final_price FROM orders WHERE phone=?", (phone,))
    orders = cursor.fetchall()
    
    # گرفتن تیکت‌ها (چت)
    cursor.execute("SELECT id, sender, message, timestamp FROM tickets WHERE phone=? ORDER BY id ASC", (phone,))
    tickets = cursor.fetchall()
    conn.close()
    
    orders_html = ""
    if orders:
        for o in orders:
            status_color = "green" if o[2] == "تحویل شده" else "orange"
            orders_html += f"""
            <div class="item-box">
                <p><strong>کد پیگیری:</strong> {o[0]} | <strong>بسته:</strong> {o[1]}</p>
                <p><strong>مبلغ:</strong> {o[3]} تومان | <strong>وضعیت:</strong> <span style="color:{status_color};">{o[2]}</span></p>
            </div>
            """
    else:
        orders_html = "<p>شما هنوز سفارشی ندارید.</p>"

    chat_html = ""
    for t in tickets:
        t_id, t_sender, t_msg, t_time = t
        if t_sender == "user":
            chat_html += f"<div class='msg-user'><b>شما:</b> {t_msg}</div><br>"
        else:
            chat_html += f"<div class='msg-admin'><b>پشتیبانی:</b> {t_msg}</div><br>"

    return render_page(f"""
    <h2>📋 داشبورد شما</h2>
    <a href="/dashboard/logout" class="btn btn-danger">خروج از حساب</a>
    <a href="/" class="btn btn-primary">صفحه اصلی</a>
    
    <hr style="border-color: rgba(255,255,255,0.2); margin: 20px 0;">
    <h3>📦 سفارشات شما</h3>
    {orders_html}

    <hr style="border-color: rgba(255,255,255,0.2); margin: 20px 0;">
    <h3>💬 چت با پشتیبانی</h3>
    <div class="chat-box">
        {chat_html if chat_html else "<p>هنوز پیامی رد و بدل نشده است.</p>"}
    </div>
    <form method="POST" action="/send_ticket">
        <input type="hidden" name="action" value="user_msg">
        <input type="text" name="message" placeholder="پیام خود را بنویسید..." required style="width: 70%;">
        <button type="submit" class="btn btn-success" style="padding: 10px 20px;">ارسال</button>
    </form>
    """)

@app.route("/dashboard/logout")
def customer_logout():
    session.pop("customer_phone", None)
    return redirect("/dashboard")

# --- ارسال پیام (چه از طرف مشتری، چه ادمین) ---
@app.route("/send_ticket", methods=["POST"])
def send_ticket():
    action = request.form.get("action")
    message = request.form.get("message")
    
    if action == "user_msg":
        phone = session.get("customer_phone")
        if not phone or not message: return redirect("/dashboard")
        sender = "user"
        name = "Customer"
    elif action == "admin_msg":
        phone = request.form.get("phone")
        if not session.get("admin_logged_in") or not message: return redirect("/admin")
        sender = "admin"
        name = "Admin"
    else:
        return redirect("/")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tickets (phone, name, sender, message) VALUES (?, ?, ?, ?)", (phone, name, sender, message))
    conn.commit()
    conn.close()
    
    print(f"\n[{sender.upper()}] پیام جدید برای {phone}: {message}\n")
    
    if sender == "user":
        return redirect("/dashboard")
    else:
        return redirect("/admin")

# --- پشتیبانی عمومی (برای کسانی که حساب ندارند) ---
@app.route("/support")
def support():
    return render_page("""
    <h2>📞 پشتیبانی</h2>
    <p>شماره تماس: 09372934161</p>
    <p>برای ارسال پیام و چت، لطفاً ابتدا وارد <a href="/dashboard" style="color:#38ef7d;">داشبورد</a> شوید.</p>
    <a href="/" class="btn btn-primary">بازگشت</a>
    """)

# ==========================================
# --- پنل مدیریت (ادمین) ---
# ==========================================
@app.route("/admin", methods=["GET", "POST"])
def admin():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if request.method == "POST":
        action = request.form.get("action")
        
        # ورود با رمز
        if action == "login":
            password = request.form.get("password")
            cursor.execute("SELECT value FROM settings WHERE key='admin_password'")
            db_password = cursor.fetchone()[0]
            if password == db_password:
                session["admin_logged_in"] = True
                return redirect("/admin")
            else:
                flash("رمز عبور اشتباه است.", "danger")
                
        # تغییر رمز
        elif action == "change_pass" and session.get("admin_logged_in"):
            new_pass = request.form.get("new_password")
            if len(new_pass) >= 4:
                cursor.execute("UPDATE settings SET value=? WHERE key='admin_password'", (new_pass,))
                conn.commit()
                flash("رمز عبور با موفقیت تغییر کرد.", "success")
            else:
                flash("رمز باید حداقل ۴ کاراکتر باشد.", "danger")

    if not session.get("admin_logged_in"):
        conn.close()
        return render_page("""
        <h2>🔐 ورود به مدیریت</h2>
        <form method="POST">
            <input type="hidden" name="action" value="login">
            <input type="password" name="password" placeholder="رمز عبور" required><br>
            <button type="submit" class="btn btn-success">ورود</button>
        </form>
        """)

    # گرفتن لیست سفارش‌ها
    cursor.execute("SELECT * FROM orders ORDER BY id DESC")
    orders = cursor.fetchall()
    
    # گرفتن لیست مشتریانی که تیکت دارند
    cursor.execute("SELECT DISTINCT phone FROM tickets")
    active_phones = [row[0] for row in cursor.fetchall()]
    
    conn.close()

    # ساخت HTML سفارش‌ها
    orders_html = ""
    for order in orders:
        o_id, track, plan, name, family, phone, status, discount, price = order
        status_color = "green" if status == "تحویل شده" else "orange"
        orders_html += f"""
        <div class="item-box">
            <p><strong>کد:</strong> {track} | <strong>بسته:</strong> {plan} | <strong>مبلغ:</strong> {price} تومان</p>
            <p><strong>مشتری:</strong> {name or 'ناشناس'} {family or ''} | <strong>شماره:</strong> {phone or 'ندارد'}</p>
            <p><strong>وضعیت:</strong> <span style="color: {status_color};">{status}</span></p>
            <form action="/admin/update/{track}" method="POST" style="display:inline;">
                <button type="submit" class="btn btn-success" style="padding: 5px; font-size: 12px;">تغییر به تحویل شده</button>
            </form>
            <form action="/admin/delete/{track}" method="POST" style="display:inline;">
                <button type="submit" class="btn btn-danger" style="padding: 5px; font-size: 12px;">حذف</button>
            </form>
        </div>
        """

    # ساخت HTML چت‌ها برای هر مشتری
    chats_html = ""
    for phone in active_phones:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT sender, message FROM tickets WHERE phone=? ORDER BY id ASC", (phone,))
        msgs = cursor.fetchall()
        conn.close()
        
        msgs_html = ""
        for m in msgs:
            if m[0] == "user":
                msgs_html += f"<div class='msg-user'><b>مشتری:</b> {m[1]}</div><br>"
            else:
                msgs_html += f"<div class='msg-admin'><b>شما:</b> {m[1]}</div><br>"
                
        chats_html += f"""
        <div class="item-box" style="border-right-color: #6dd5ed;">
            <h4>چت با شماره: {phone}</h4>
            <div class="chat-box" style="max-height: 150px;">
                {msgs_html}
            </div>
            <form method="POST" action="/send_ticket">
                <input type="hidden" name="action" value="admin_msg">
                <input type="hidden" name="phone" value="{phone}">
                <input type="text" name="message" placeholder="پاسخ خود را بنویسید..." required style="width: 60%;">
                <button type="submit" class="btn btn-info" style="padding: 5px;">ارسال پاسخ</button>
            </form>
        </div>
        """

    return render_page(f"""
    <h2>👨‍💻 پنل مدیریت</h2>
    <a href="/admin/logout" class="btn btn-danger">خروج</a>
    
    <hr style="border-color: rgba(255,255,255,0.2); margin: 20px 0;">
    <h3>🔑 تغییر رمز عبور</h3>
    <form method="POST">
        <input type="hidden" name="action" value="change_pass">
        <input type="password" name="new_password" placeholder="رمز جدید" required style="width: 60%;">
        <button type="submit" class="btn btn-info">تغییر</button>
    </form>

    <hr style="border-color: rgba(255,255,255,0.2); margin: 20px 0;">
    <h3>📦 لیست سفارش‌ها</h3>
    {orders_html if orders_html else "<p>هیچ سفارشی وجود ندارد.</p>"}

    <hr style="border-color: rgba(255,255,255,0.2); margin: 20px 0;">
    <h3>🎫 پشتیبانی (چت با مشتری‌ها)</h3>
    {chats_html if chats_html else "<p>هیچ پیامی وجود ندارد.</p>"}
    """)

# --- عملیات ادمین ---
@app.route("/admin/update/<track>", methods=["POST"])
def admin_update(track):
    if not session.get("admin_logged_in"): return redirect("/admin")
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status='تحویل شده' WHERE track_code=?", (track,))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/delete/<track>", methods=["POST"])
def admin_delete(track):
    if not session.get("admin_logged_in"): return redirect("/admin")
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders WHERE track_code=?", (track,))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect("/admin")

if __name__ == "__main__":
    print("سایت ساریا شاپ (نسخه نهایی با چت) روشن شد...")
    app.run(debug=True)