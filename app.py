import math

import streamlit as st


LOW_STOCK_THRESHOLD = 10


def calculate_stock_value(product: dict) -> float:
    return product["unit_price"] * product["quantity"]


def get_stock_status(quantity: int) -> str:
    if quantity == 0:
        return "OUT OF STOCK"
    if quantity < LOW_STOCK_THRESHOLD:
        return "LOW STOCK"
    return "OK"


def linear_search_by_id(inventory: list[dict], target_id: str) -> int:
    normalized_id = target_id.strip().casefold()
    for index, product in enumerate(inventory):
        if product["product_id"].casefold() == normalized_id:
            return index
    return -1


def binary_search_by_id(inventory: list[dict], target_id: str) -> int:
    normalized_id = target_id.strip().casefold()
    low = 0
    high = len(inventory) - 1
    while low <= high:
        middle = (low + high) // 2
        middle_id = inventory[middle]["product_id"].casefold()
        if middle_id == normalized_id:
            return middle
        if middle_id < normalized_id:
            low = middle + 1
        else:
            high = middle - 1
    return -1


def bubble_sort_by_id(inventory: list[dict]) -> list[dict]:
    sorted_inventory = [product.copy() for product in inventory]
    for end in range(len(sorted_inventory) - 1, 0, -1):
        swapped = False
        for index in range(end):
            current_id = sorted_inventory[index]["product_id"].casefold()
            next_id = sorted_inventory[index + 1]["product_id"].casefold()
            if current_id > next_id:
                sorted_inventory[index], sorted_inventory[index + 1] = (
                    sorted_inventory[index + 1],
                    sorted_inventory[index],
                )
                swapped = True
        if not swapped:
            break
    return sorted_inventory


def product_table_rows(inventory: list[dict]) -> list[dict]:
    return [
        {
            "Product ID": product["product_id"],
            "Product name": product["name"],
            "Unit price": f"{product['unit_price']:.2f}",
            "Quantity": product["quantity"],
            "Stock value": f"{calculate_stock_value(product):.2f}",
            "Status": get_stock_status(product["quantity"]),
        }
        for product in inventory
    ]


def show_product_details(product: dict) -> None:
    st.markdown(f"**{product['name']}** · Product ID: `{product['product_id']}`")
    columns = st.columns(4)
    columns[0].metric("Unit price", f"{product['unit_price']:.2f}")
    columns[1].metric("Quantity", product["quantity"])
    columns[2].metric("Stock value", f"{calculate_stock_value(product):.2f}")
    columns[3].metric("Status", get_stock_status(product["quantity"]))


st.set_page_config(
    page_title="Inventory management",
    page_icon=":material/inventory_2:",
    layout="wide",
)
st.session_state.setdefault("inventory", [])

st.title("Inventory management system")
st.caption(
    "Manage product records, stock transactions, searches, and stock levels. "
    "Inventory is held in this browser session and is cleared when the session ends."
)

inventory = st.session_state["inventory"]
(
    register_tab,
    inventory_tab,
    update_tab,
    linear_search_tab,
    binary_search_tab,
    sort_tab,
    alerts_tab,
    report_tab,
) = st.tabs(
    [
        "Register product",
        "Inventory",
        "Update stock",
        "Linear search",
        "Binary search",
        "Bubble sort",
        "Stock monitoring",
        "Summary report",
    ]
)

with register_tab:
    st.subheader("Register a new product")
    with st.form("register_product_form", clear_on_submit=True):
        product_id = st.text_input(
            "Product ID", max_chars=50, key="register_product_id"
        )
        name = st.text_input(
            "Product name", max_chars=100, key="register_product_name"
        )
        price_column, quantity_column = st.columns(2)
        unit_price = price_column.number_input(
            "Unit price",
            min_value=0.0,
            step=0.01,
            format="%.2f",
            key="register_unit_price",
        )
        quantity = quantity_column.number_input(
            "Available stock quantity",
            min_value=0,
            step=1,
            key="register_quantity",
        )
        register_submitted = st.form_submit_button("Register product", type="primary")

    if register_submitted:
        normalized_id = product_id.strip().upper()
        normalized_name = name.strip()
        if not normalized_id:
            st.error("Product ID cannot be empty.")
        elif linear_search_by_id(inventory, normalized_id) != -1:
            st.error(f"Product ID '{normalized_id}' already exists.")
        elif not normalized_name:
            st.error("Product name cannot be empty.")
        elif not math.isfinite(unit_price) or unit_price < 0:
            st.error("Unit price must be a finite, non-negative number.")
        elif not isinstance(quantity, int) or quantity < 0:
            st.error("Available stock quantity must be a non-negative whole number.")
        else:
            inventory.append(
                {
                    "product_id": normalized_id,
                    "name": normalized_name,
                    "unit_price": float(unit_price),
                    "quantity": int(quantity),
                }
            )
            st.success(f"Product '{normalized_name}' (ID: {normalized_id}) registered.")

with inventory_tab:
    st.subheader("All registered products")
    if inventory:
        st.dataframe(product_table_rows(inventory), hide_index=True)
    else:
        st.info("No products found. Register a product to get started.")

with update_tab:
    st.subheader("Receive or sell stock")
    if not inventory:
        st.info("Inventory is empty. Register a product before updating stock.")
    else:
        product_ids = [product["product_id"] for product in inventory]
        with st.form("update_stock_form"):
            selected_id = st.selectbox(
                "Product", product_ids, key="transaction_product"
            )
            transaction_type = st.selectbox(
                "Transaction type",
                ["Receive stock", "Sell stock"],
                key="transaction_type",
            )
            amount = st.number_input(
                "Quantity",
                min_value=0,
                step=1,
                key="transaction_quantity",
            )
            update_submitted = st.form_submit_button("Apply transaction", type="primary")

        if update_submitted:
            product_index = linear_search_by_id(inventory, selected_id)
            product = inventory[product_index]
            if not isinstance(amount, int) or amount < 0:
                st.error("Transaction quantity must be a non-negative whole number.")
            elif transaction_type == "Receive stock":
                transaction_amount = amount
                product["quantity"] += transaction_amount
                st.success(
                    f"Received {transaction_amount} units. "
                    f"Updated quantity: {product['quantity']}."
                )
            elif amount > product["quantity"]:
                st.error(
                    f"Cannot sell {amount} units. "
                    f"Only {product['quantity']} units are available."
                )
            else:
                product["quantity"] -= amount
                st.success(
                    f"Sold {amount} units. "
                    f"Updated quantity: {product['quantity']}."
                )
            with st.container(border=True):
                show_product_details(product)

with linear_search_tab:
    st.subheader("Find a product with linear search")
    with st.form("linear_search_form"):
        linear_target = st.text_input("Product ID", key="linear_search_id")
        linear_submitted = st.form_submit_button("Search inventory")
    if linear_submitted:
        if not inventory:
            st.info("Inventory is empty.")
        else:
            found_index = linear_search_by_id(inventory, linear_target)
            if found_index == -1:
                st.warning(f"No product found with ID '{linear_target.strip().upper()}'.")
            else:
                st.success("Product found.")
                with st.container(border=True):
                    show_product_details(inventory[found_index])

with binary_search_tab:
    st.subheader("Find a product with binary search")
    st.caption("Binary search sorts the inventory by product ID first when needed.")
    with st.form("binary_search_form"):
        binary_target = st.text_input("Product ID", key="binary_search_id")
        binary_submitted = st.form_submit_button("Search inventory")
    if binary_submitted:
        if not inventory:
            st.info("Inventory is empty.")
        else:
            inventory[:] = bubble_sort_by_id(inventory)
            found_index = binary_search_by_id(inventory, binary_target)
            st.info("Inventory sorted by product ID for binary search.")
            if found_index == -1:
                st.warning(f"No product found with ID '{binary_target.strip().upper()}'.")
            else:
                st.success("Product found.")
                with st.container(border=True):
                    show_product_details(inventory[found_index])

with sort_tab:
    st.subheader("Sort products by ID")
    st.caption("Uses bubble sort to order product IDs in ascending order.")
    if not inventory:
        st.info("Inventory is empty. Nothing to sort.")
    elif st.button("Sort inventory", key="sort_inventory_button"):
        inventory[:] = bubble_sort_by_id(inventory)
        st.success("Inventory sorted in ascending order by product ID.")
        st.dataframe(product_table_rows(inventory), hide_index=True)
    else:
        st.dataframe(product_table_rows(inventory), hide_index=True)

with alerts_tab:
    st.subheader("Stock level monitoring")
    if not inventory:
        st.info("Inventory is empty.")
    else:
        out_of_stock = [product for product in inventory if product["quantity"] == 0]
        low_stock = [
            product
            for product in inventory
            if 0 < product["quantity"] < LOW_STOCK_THRESHOLD
        ]
        needs_restock = [
            product
            for product in inventory
            if product["quantity"] < LOW_STOCK_THRESHOLD
        ]

        alert_columns = st.columns(3)
        alert_columns[0].metric("Out of stock", len(out_of_stock))
        alert_columns[1].metric(f"Low stock (below {LOW_STOCK_THRESHOLD})", len(low_stock))
        alert_columns[2].metric("Requiring restock", len(needs_restock))

        st.markdown("**Out of stock**")
        if out_of_stock:
            st.dataframe(product_table_rows(out_of_stock), hide_index=True)
        else:
            st.success("No out-of-stock products.")

        st.markdown(f"**Low stock (1–{LOW_STOCK_THRESHOLD - 1} units)**")
        if low_stock:
            st.dataframe(product_table_rows(low_stock), hide_index=True)
        else:
            st.success("No low-stock products.")

        st.markdown("**Products requiring restock**")
        if needs_restock:
            st.dataframe(product_table_rows(needs_restock), hide_index=True)
        else:
            st.success("All products have sufficient stock.")

with report_tab:
    st.subheader("Inventory summary report")
    total_products = len(inventory)
    total_units = sum(product["quantity"] for product in inventory)
    total_value = sum(calculate_stock_value(product) for product in inventory)
    low_stock_count = sum(
        product["quantity"] < LOW_STOCK_THRESHOLD for product in inventory
    )
    out_of_stock_count = sum(product["quantity"] == 0 for product in inventory)

    report_columns = st.columns(3)
    report_columns[0].metric("Registered products", total_products)
    report_columns[1].metric("Total units in stock", total_units)
    report_columns[2].metric("Total inventory value", f"{total_value:.2f}")

    stock_columns = st.columns(2)
    stock_columns[0].metric(
        f"Low-stock products (< {LOW_STOCK_THRESHOLD})", low_stock_count
    )
    stock_columns[1].metric("Out-of-stock products", out_of_stock_count)

    if inventory:
        highest_value_product = max(inventory, key=calculate_stock_value)
        st.metric(
            "Highest stock value product",
            f"{highest_value_product['name']} ({highest_value_product['product_id']})",
            f"{calculate_stock_value(highest_value_product):.2f}",
        )
    else:
        st.metric("Highest stock value product", "N/A")
