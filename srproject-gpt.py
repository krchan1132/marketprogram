from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = "마트프로그램-secret-key"

shops = []

cart = {}


# ========================================
# 공통 함수
# ========================================

def get_current_shop():
    """현재 로그인한 매장을 반환한다."""
    shopid = session.get("shopid")

    if shopid is None:
        return None

    for shop in shops:
        if shop["id"] == shopid:
            return shop

    return None


def get_total_price():
    """현재 로그인한 매장의 장바구니 총액을 반환한다."""
    shopid = session.get("shopid")

    if shopid is None or shopid not in cart:
        return 0

    total = 0

    for item in cart[shopid]:
        total += item["price"]

    return total


# ========================================
# 메인 화면
# ========================================

@app.route("/")
def index():
    return render_template("srproject-gpt.html")


# ========================================
# 매장 등록
# ========================================

@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        shopname = request.form.get("shopname", "").strip()
        shopid = request.form.get("shopid", "").strip()
        password = request.form.get("password", "")

        if shopname == "" or shopid == "" or password == "":
            message = "매장 이름, 매장 ID, 비밀번호를 모두 입력하세요."
            return render_template("register.html", message=message)

        # 같은 ID를 가진 매장이 있는지 확인
        for shop in shops:
            if shop["id"] == shopid:
                message = "이미 존재하는 매장 ID입니다."
                return render_template("register.html", message=message)

        # 새로운 매장 생성
        new_shop = {
            "id": shopid,
            "name": shopname,
            "password": password,
            "products": []
        }

        shops.append(new_shop)
        cart[shopid] = []

        return redirect("/login")

    return render_template("register.html", message=message)


# ========================================
# 로그인
# ========================================

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        shopid = request.form.get("shopid", "").strip()
        password = request.form.get("password", "")

        for shop in shops:
            if shop["id"] == shopid and shop["password"] == password:
                session["shopid"] = shopid

                if shopid not in cart:
                    cart[shopid] = []

                return redirect("/shop")

        message = "매장 ID 또는 비밀번호가 올바르지 않습니다."

    return render_template("login.html", message=message)


# ========================================
# 매장 메인 화면
# ========================================

@app.route("/shop")
def shop():
    current_shop = get_current_shop()

    if current_shop is None:
        return redirect("/login")

    return render_template(
        "shop.html",
        shop=current_shop,
        products=current_shop["products"]
    )


# ========================================
# 로그아웃
# ========================================

@app.route("/logout")
def logout():
    session.pop("shopid", None)
    return redirect("/")


# ========================================
# 상품 등록
# ========================================

@app.route("/product_register", methods=["GET", "POST"])
def product_register():
    current_shop = get_current_shop()

    if current_shop is None:
        return redirect("/login")

    message = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()

        try:
            shelf = int(request.form.get("shelf", ""))
            stock = int(request.form.get("stock", ""))
            price = int(request.form.get("price", ""))
        except ValueError:
            message = "선반 번호, 재고, 가격은 숫자로 입력하세요."
            return render_template(
                "add.html",
                message=message,
                shop=current_shop
            )

        if name == "" or category == "":
            message = "상품 이름과 구분을 입력하세요."
            return render_template(
                "add.html",
                message=message,
                shop=current_shop
            )

        if shelf < 1:
            message = "선반 번호는 1 이상이어야 합니다."
            return render_template(
                "add.html",
                message=message,
                shop=current_shop
            )

        if stock < 0:
            message = "재고는 0 이상이어야 합니다."
            return render_template(
                "add.html",
                message=message,
                shop=current_shop
            )

        if price < 0:
            message = "가격은 0 이상이어야 합니다."
            return render_template(
                "add.html",
                message=message,
                shop=current_shop
            )

        # 현재 매장에 이미 같은 이름의 상품이 있는지 확인
        for product in current_shop["products"]:
            if product[0] == name:
                message = "이 매장에 이미 등록된 상품입니다."
                return render_template(
                    "add.html",
                    message=message,
                    shop=current_shop
                )

        # 상품 정보
        # [상품명, 구분, 선반, 재고, 가격]
        product = [name, category, shelf, stock, price]

        # 현재 매장의 상품 목록에만 추가된다.
        current_shop["products"].append(product)

        return redirect("/shop")

    return render_template(
        "add.html",
        message=message,
        shop=current_shop
    )


# ========================================
# 상품 제거
# ========================================

@app.route("/remove", methods=["GET", "POST"])
def remove():
    current_shop = get_current_shop()

    if current_shop is None:
        return redirect("/login")

    message = ""

    if request.method == "POST":
        product_name = request.form.get("product_name", "").strip()

        for i in range(len(current_shop["products"])):
            if current_shop["products"][i][0] == product_name:
                current_shop["products"].pop(i)
                message = "상품 정보가 제거되었습니다."
                break
        else:
            message = "해당 상품을 찾을 수 없습니다."

    return render_template(
        "remove.html",
        message=message,
        shop=current_shop
    )


# ========================================
# 상품 검색
# ========================================

@app.route("/search", methods=["GET", "POST"])
def search():
    current_shop = get_current_shop()

    if current_shop is None:
        return redirect("/login")

    result = None
    message = ""

    if request.method == "POST":
        searchname = request.form.get("product_name", "").strip()

        # 현재 매장의 상품만 검색한다.
        ###dsadasdas
        for product in current_shop["products"]:
            if searchname == product[0]:
                result = {
                    "name": product[0],
                    "category": product[1],
                    "shelf": product[2],
                    "stock": product[3],
                    "price": product[4]
                }
                break

        if result is None:
            message = "이 매장에 등록되어 있지 않은 상품입니다."

    return render_template(
        "search.html",
        result=result,
        message=message,
        shop=current_shop
    )


# ========================================
# 상품 구매 / 장바구니
# ========================================

@app.route("/buy", methods=["GET", "POST"])
def buy():
    current_shop = get_current_shop()

    if current_shop is None:
        return redirect("/login")

    shopid = current_shop["id"]

    if shopid not in cart:
        cart[shopid] = []

    message = ""

    if request.method == "POST":
        product_name = request.form.get("product_name", "").strip()

        try:
            purchasecount = int(request.form.get("quantity", ""))
        except ValueError:
            message = "수량을 올바르게 입력하세요."
            return render_template(
                "buy.html",
                message=message,
                cart=cart[shopid],
                totalprice=get_total_price(),
                shop=current_shop
            )

        if purchasecount <= 0:
            message = "수량은 1개 이상이어야 합니다."
        else:
            found = False

            for product in current_shop["products"]:
                if product_name == product[0]:
                    found = True

                    if product[3] < purchasecount:
                        message = "재고가 부족합니다."
                    else:
                        price = product[4] * purchasecount

                        cart[shopid].append({
                            "name": product[0],
                            "quantity": purchasecount,
                            "price": price
                        })

                        message = (
                            f"{product[0]} {purchasecount}개가 "
                            f"장바구니에 담겼습니다."
                        )
                    break

            if not found:
                message = "이 매장에 등록되지 않은 상품입니다."

    return render_template(
        "buy.html",
        message=message,
        cart=cart[shopid],
        totalprice=get_total_price(),
        shop=current_shop
    )


# ========================================
# 결제
# ========================================

@app.route("/checkout", methods=["POST"])
def checkout():
    current_shop = get_current_shop()

    if current_shop is None:
        return redirect("/login")

    shopid = current_shop["id"]

    if shopid not in cart or len(cart[shopid]) == 0:
        return redirect("/buy")

    # 결제 직전에 모든 상품의 재고를 다시 확인한다.
    for item in cart[shopid]:
        for product in current_shop["products"]:
            if item["name"] == product[0]:
                if product[3] < item["quantity"]:
                    return redirect("/buy")
                break
        else:
            return redirect("/buy")

    # 모든 상품의 재고 감소
    for item in cart[shopid]:
        for product in current_shop["products"]:
            if item["name"] == product[0]:
                product[3] -= item["quantity"]
                break

    # 현재 매장의 장바구니만 비운다.
    cart[shopid].clear()

    return redirect("/shop")


# ========================================
# 실행
# ========================================

if __name__ == "__main__":
    app.run(debug=True)

#주석
#주석 석환