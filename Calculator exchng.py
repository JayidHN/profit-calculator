
import streamlit as st
import requests

st.set_page_config(
    page_title="Product Profit Calculator",
    page_icon="💰",
    layout="wide"
)

st.markdown(
    """
    <style>
    .block-container {
        width: min(100% - 2rem, 1100px);
        padding: 2rem 1rem;
    }
    [data-testid="stNumberInput"] button {
        display: none;
    }
    [data-testid="stNumberInput"] input::-webkit-inner-spin-button,
    [data-testid="stNumberInput"] input::-webkit-outer-spin-button {
        -webkit-appearance: none;
        margin: 0;
    }
    [data-testid="stNumberInput"] input {
        -moz-appearance: textfield;
    }
    @media (max-width: 640px) {
        .block-container {
            width: 100%;
            padding: 1rem 0.75rem;
        }
        [data-testid="stHorizontalBlock"] {
            flex-direction: column;
            gap: 0.5rem;
        }
        [data-testid="stHorizontalBlock"] [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.4rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("💰 Product Profit Calculator")
st.caption("Calculate your business profit in Bangladeshi Taka")

st.divider()

# Currency options
currencies = {
    "BDT - Bangladeshi Taka": "BDT",
    "USD - US Dollar": "USD",
    "CNY - Chinese Yuan": "CNY",
    "KZT - Kazakh Tenge": "KZT",
    "EUR - Euro": "EUR",
    "GBP - British Pound": "GBP",
    "INR - Indian Rupee": "INR",
    "AED - UAE Dirham": "AED",
    "SAR - Saudi Riyal": "SAR",
    "JPY - Japanese Yen": "JPY",
    "Other Currency": "OTHER"
}

st.subheader("🌍 Currency Settings")

selected = st.selectbox(
    "Select Currency",
    list(currencies.keys())
)

currency = currencies[selected]

if currency == "OTHER":
    currency = st.text_input(
        "Enter 3-letter currency code",
        placeholder="Example: MYR"
    ).strip().upper()

manual_rate = st.text_input(
    "Exchange Rate (Optional)",
    placeholder="Leave empty for automatic rate"
)

st.caption("Example: 1 USD = how many BDT?")

st.divider()

st.subheader("📦 Product Details")

with st.form("profit_form"):

    product_name = st.text_input(
        "Product Name (Optional)",
        placeholder="Enter product name"
    )

    col1, col2 = st.columns(2)

    with col1:
        buying = st.number_input(
            "Total Buying Price (for all quantity)",
            min_value=0.0,
            value=None,
            step=1.0
        )

    with col2:
        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=None,
            step=1,
            format="%d"
        )

    col1, col2 = st.columns(2)

    with col1:
        weight = st.number_input(
            "Total Weight (kg) (Optional)",
            min_value=0.0,
            value=None,
            step=1.0
        )

    with col2:
        shipping_per_kg = st.number_input(
            "Shipping Price per kg (Optional)",
            min_value=0.0,
            value=None,
            step=1.0
        )

    shipping_selected = st.selectbox(
        "Shipping Currency",
        list(currencies.keys()),
        index=0
    )
    shipping_currency = currencies[shipping_selected]

    if shipping_currency == "OTHER":
        shipping_currency = st.text_input(
            "Enter Shipping 3-letter Currency Code",
            placeholder="Example: CNY"
        ).strip().upper()

    col1, col2 = st.columns(2)

    with col1:
        courier_cost = st.number_input(
            "Bangladesh Courier Cost (BDT) (Optional)",
            min_value=0.0,
            value=None,
            step=1.0
        )

    with col2:
        tax_cost = st.number_input(
            "Tax Cost (BDT) (Optional)",
            min_value=0.0,
            value=None,
            step=1.0
        )

    col1, col2 = st.columns(2)

    with col1:
        other_cost = st.number_input(
            "Other Cost (BDT) (Optional)",
            min_value=0.0,
            value=None,
            step=1.0
        )

    calculate = st.form_submit_button(
        "Calculate Total Cost",
        use_container_width=True
    )


def get_exchange_rate(code):

    if code == "BDT":
        return 1.0, "BDT (Base currency)"

    url = f"https://open.er-api.com/v6/latest/{code}"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    data = response.json()

    if data.get("result") != "success":
        raise ValueError("Exchange rate unavailable")

    rate = data["rates"]["BDT"]

    return rate, data.get("time_last_update_utc", "Online")


if calculate:
    if not currency or len(currency) != 3:
        st.error("Please enter a valid 3-letter currency code.")
    elif shipping_currency and len(shipping_currency) != 3:
        st.error("Please enter a valid 3-letter shipping currency code.")
    elif buying is None:
        st.error("Please enter the buying price.")
    elif quantity is None:
        st.error("Please enter the quantity.")
    else:
        try:
            weight = weight or 0.0
            shipping_per_kg = shipping_per_kg or 0.0
            courier_cost = courier_cost or 0.0
            tax_cost = tax_cost or 0.0
            other_cost = other_cost or 0.0

            if manual_rate.strip():
                rate = float(manual_rate)
                if rate <= 0:
                    raise ValueError("Exchange rate must be positive")
                rate_source = "Manual Exchange Rate"
            else:
                with st.spinner("Getting live exchange rate..."):
                    rate, rate_source = get_exchange_rate(currency)

            bdt_buying = buying * rate
            if shipping_currency == "BDT":
                shipping_rate = 1.0
            elif shipping_currency == currency and manual_rate.strip():
                shipping_rate = rate
            else:
                with st.spinner("Getting shipping currency exchange rate..."):
                    shipping_rate, _ = get_exchange_rate(shipping_currency)

            bdt_shipping = shipping_per_kg * weight * shipping_rate
            bdt_total_buying = buying * rate
            bdt_total_investment = (
                bdt_total_buying
                + bdt_shipping
                + courier_cost
                + tax_cost
                + other_cost
            )
            bdt_unit_cost = bdt_total_investment / quantity

            st.session_state["cost_result"] = {
                "product_name": product_name,
                "quantity": quantity,
                "bdt_buying": bdt_buying,
                "bdt_total_buying": bdt_total_buying,
                "bdt_shipping": bdt_shipping,
                "courier_cost": courier_cost,
                "tax_cost": tax_cost,
                "other_cost": other_cost,
                "bdt_total_investment": bdt_total_investment,
                "bdt_unit_cost": bdt_unit_cost,
                "currency": currency,
                "rate": rate,
                "rate_source": rate_source,
            }

        except ValueError as e:
            st.error(f"Invalid input or exchange rate: {e}")
        except requests.RequestException:
            st.error(
                "Internet connection or exchange rate service "
                "unavailable. Please enter the exchange rate manually."
            )
        except (KeyError, TypeError):
            st.error("Could not read exchange rate. Try again.")

if "cost_result" in st.session_state:
    result = st.session_state["cost_result"]

    st.divider()
    st.subheader("📊 Cost Report")

    st.success(
        f"Exchange Rate: 1 {result['currency']} = {result['rate']:,.4f} BDT"
    )
    st.caption(f"Rate Source: {result['rate_source']}")

    if result["product_name"]:
        st.write(f"**Product:** {result['product_name']}")

    st.write(f"**Quantity:** {result['quantity']}")

    col1, col2 = st.columns(2)
    col1.metric(
        "Total Cost",
        f"৳{result['bdt_total_investment']:,.2f}"
    )
    col2.metric(
        "Cost per Product",
        f"৳{result['bdt_unit_cost']:,.2f}"
    )

    st.subheader("💰 Profit Percentage")
    profit_percentage = st.number_input(
        "Enter Profit Percentage",
        min_value=0.0,
        max_value=1000.0,
        value=20.0,
        step=1.0
    )

    target_unit_price = result["bdt_unit_cost"] * (
        1 + profit_percentage / 100
    )
    target_unit_profit = target_unit_price - result["bdt_unit_cost"]
    target_total_sales = target_unit_price * result["quantity"]
    target_total_profit = target_unit_profit * result["quantity"]

    col1, col2 = st.columns(2)
    col1.metric(
        "Selling Price per Product",
        f"৳{target_unit_price:,.2f}"
    )
    col2.metric(
        "Benefit per Product",
        f"৳{target_unit_profit:,.2f}"
    )

    col1, col2 = st.columns(2)
    col1.metric(
        "Total Selling Amount",
        f"৳{target_total_sales:,.2f}"
    )
    col2.metric(
        "Total Benefit",
        f"৳{target_total_profit:,.2f}"
    )

    st.divider()
    st.subheader("Total Business Report")

    col1, col2 = st.columns(2)
    col1.metric(
        "Total Investment",
        f"৳{result['bdt_total_investment']:,.2f}"
    )
    col2.metric(
        "Buying Cost",
        f"৳{result['bdt_total_buying']:,.2f}"
    )

    if result["bdt_shipping"] > 0:
        st.metric("Shipping Cost", f"৳{result['bdt_shipping']:,.2f}")
    if result["courier_cost"] > 0:
        st.metric("Courier Cost", f"৳{result['courier_cost']:,.2f}")
    if result["tax_cost"] > 0:
        st.metric("Tax", f"৳{result['tax_cost']:,.2f}")
    if result["other_cost"] > 0:
        st.metric("Other Cost", f"৳{result['other_cost']:,.2f}")

    st.metric("Profit Percentage", f"{profit_percentage:.2f}%")
    st.success("STATUS: PROFIT 📈")

st.divider()

st.caption("Product Profit Calculator | All results in BDT")
