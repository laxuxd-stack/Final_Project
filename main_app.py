import tkinter as tk
from tkinter import Frame, Label, Button, Entry
from quote_logic import (
    load_packages,
    calculate_subtotal,
    calculate_combo_discount,
    convert_currency,
)


def main():
    """Load packages.csv and start the Tkinter GUI."""
    try:
        packages = load_packages("packages.csv")
    except FileNotFoundError:
        print("Error: packages.csv was not found in the project folder.")
        return

    root = tk.Tk()
    root.option_add("*Font", "Helvetica 10")
    root.configure(bg="#EEF2F6")

    frm_main = Frame(root, bg="#EEF2F6")
    frm_main.master.title("Streaming Quote Calculator")
    frm_main.pack(padx=14, pady=12, fill=tk.BOTH, expand=1)

    setup_main(frm_main, packages)
    frm_main.mainloop()


def setup_main(frm, packages):
    """Create a button-based point-of-sale interface for quoting packages."""
    selected_quantities = {}
    current_tier = ["standard_bcv"]

    # Map internal tier keys to readable button labels.
    tier_labels = {
        "standard_bcv": "Standard BCV",
        "standard_crypto": "Standard Crypto",
        "reseller_bcv": "Reseller BCV",
        "reseller_crypto": "Reseller Crypto",
    }

    # --- SECTION 1: TOP BAR (Price Tier Buttons + Exchange Rate) ---
    frm_top = Frame(
        frm,
        bg="#FFFFFF",
        bd=0,
        highlightbackground="#CBD5E1",
        highlightthickness=1,
        padx=12,
        pady=10,
    )
    frm_top.grid(row=0, column=0, sticky="ew", pady=(0, 10))

    lbl_tier_title = Label(
        frm_top,
        text="Price Tier:",
        bg="#FFFFFF",
        fg="#1E293B",
        font=("Helvetica", 10, "bold"),
    )
    lbl_tier_title.grid(row=0, column=0, padx=(0, 8), sticky="w")

    tier_buttons = {}

    def select_tier(new_tier):
        """Switch the active price tier and refresh all buttons and totals."""
        current_tier[0] = new_tier
        refresh_tier_buttons()
        refresh_product_buttons()
        update_totals()

    def make_tier_handler(tier_key):
        """Return a button click handler bound to a specific price tier."""
        def handler():
            select_tier(tier_key)
        return handler

    col_index = 1
    for tier_key, label_text in tier_labels.items():
        btn = Button(
            frm_top,
            text=label_text,
            width=14,
            pady=5,
            bd=1,
            relief="flat",
            cursor="hand2",
            command=make_tier_handler(tier_key),
        )
        btn.grid(row=0, column=col_index, padx=4)
        tier_buttons[tier_key] = btn
        col_index += 1

    # Exchange rate input beside the tier buttons.
    lbl_rate = Label(
        frm_top,
        text="Rate (Bs/$):",
        bg="#FFFFFF",
        fg="#1E293B",
        font=("Helvetica", 10, "bold"),
    )
    lbl_rate.grid(row=0, column=col_index, padx=(16, 4), sticky="e")

    ent_rate = Entry(
        frm_top,
        width=8,
        justify="center",
        font=("Helvetica", 10, "bold"),
        bd=1,
        relief="solid",
    )
    ent_rate.insert(0, "50.00")
    ent_rate.grid(row=0, column=col_index + 1, padx=(0, 6), ipady=3)

    btn_apply_rate = Button(
        frm_top,
        text="Apply",
        bg="#DBEAFE",
        fg="#1D4ED8",
        activebackground="#BFDBFE",
        activeforeground="#1E40AF",
        font=("Helvetica", 10, "bold"),
        bd=0,
        relief="flat",
        cursor="hand2",
        padx=10,
        pady=4,
    )
    btn_apply_rate.grid(row=0, column=col_index + 2)

    # --- SECTION 2: PRODUCT CATALOG GRID (3 Columns x 9 Rows) ---
    frm_catalog = Frame(frm, bg="#EEF2F6")
    frm_catalog.grid(row=1, column=0, sticky="nsew", pady=(0, 10))

    columns_per_row = 3
    for col in range(columns_per_row):
        frm_catalog.grid_columnconfigure(col, weight=1, uniform="catalog_col")

    product_buttons = {}
    minus_buttons = {}

    def add_one(pkg_id):
        """Add 1 unit of the clicked product and recalculate totals."""
        if pkg_id in selected_quantities:
            selected_quantities[pkg_id] += 1
        else:
            selected_quantities[pkg_id] = 1
        refresh_product_buttons()
        update_totals()

    def remove_one(pkg_id):
        """Subtract 1 unit of the clicked product and recalculate totals."""
        if pkg_id in selected_quantities:
            selected_quantities[pkg_id] -= 1
            if selected_quantities[pkg_id] <= 0:
                selected_quantities.pop(pkg_id)
        refresh_product_buttons()
        update_totals()

    def make_add_handler(pkg_id):
        """Return a click handler that adds 1 unit of pkg_id."""
        def handler():
            add_one(pkg_id)
        return handler

    def make_remove_handler(pkg_id):
        """Return a click handler that removes 1 unit of pkg_id."""
        def handler():
            remove_one(pkg_id)
        return handler

    # Build a 3-column grid of clickable product buttons from packages.csv.
    item_index = 0
    for pkg_id, info in packages.items():
        row_num = item_index // columns_per_row
        col_num = item_index % columns_per_row

        cell = Frame(frm_catalog, bg="#EEF2F6")
        cell.grid(row=row_num, column=col_num, padx=4, pady=3, sticky="ew")
        cell.grid_columnconfigure(0, weight=1)

        btn_prod = Button(
            cell,
            text=info["name"],
            width=26,
            height=2,
            justify="center",
            bd=1,
            relief="groove",
            cursor="hand2",
            command=make_add_handler(pkg_id),
        )
        btn_prod.grid(row=0, column=0, sticky="ew")

        btn_minus = Button(
            cell,
            text="−",
            width=3,
            bg="#E2E8F0",
            fg="#94A3B8",
            disabledforeground="#94A3B8",
            activebackground="#991B1B",
            activeforeground="#FFFFFF",
            font=("Helvetica", 14, "bold"),
            bd=1,
            relief="flat",
            cursor="hand2",
            command=make_remove_handler(pkg_id),
        )
        btn_minus.grid(row=0, column=1, padx=(3, 0), sticky="ns")

        product_buttons[pkg_id] = btn_prod
        minus_buttons[pkg_id] = btn_minus
        item_index += 1

    # --- SECTION 3: SUMMARY & TOTALS PANEL ---
    frm_bottom = Frame(
        frm,
        bg="#FFFFFF",
        bd=0,
        highlightbackground="#CBD5E1",
        highlightthickness=1,
        padx=14,
        pady=12,
    )
    frm_bottom.grid(row=2, column=0, sticky="ew")

    lbl_items = Label(
        frm_bottom,
        text="Selected: None",
        bg="#FFFFFF",
        fg="#334155",
        font=("Helvetica", 10),
        justify=tk.LEFT,
        wraplength=780,
    )
    lbl_items.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

    lbl_result = Label(
        frm_bottom,
        text="Subtotal: $0.00   |   Combo Discount: -$0.00   |   TOTAL: $0.00 (0.00 Bs)",
        bg="#FFFFFF",
        fg="#166534",
        font=("Helvetica", 12, "bold"),
    )
    lbl_result.grid(row=1, column=0, sticky="w")

    # Container on the right for action buttons (Clear All and upcoming Copy Message).
    frm_actions = Frame(frm_bottom, bg="#FFFFFF")
    frm_actions.grid(row=1, column=1, sticky="e", padx=(16, 0))

    btn_clear = Button(
        frm_actions,
        text="Clear All",
        bg="#DC2626",
        fg="#FFFFFF",
        activebackground="#B91C1C",
        activeforeground="#FFFFFF",
        font=("Helvetica", 10, "bold"),
        bd=0,
        relief="flat",
        padx=14,
        pady=6,
        cursor="hand2",
    )
    btn_clear.grid(row=0, column=0)

    lbl_status = Label(
        frm_bottom,
        text="",
        bg="#FFFFFF",
        fg="#DC2626",
        font=("Helvetica", 9, "bold"),
    )
    lbl_status.grid(row=2, column=0, columnspan=2, sticky="w", pady=(6, 0))

    frm_bottom.grid_columnconfigure(0, weight=1)

    # --- REFRESH & CALCULATION FUNCTIONS ---
    def refresh_tier_buttons():
        """Highlight the active price tier button in dark blue."""
        active_tier = current_tier[0]
        for tier_key, btn in tier_buttons.items():
            if tier_key == active_tier:
                btn.config(
                    bg="#1D4ED8",
                    fg="#FFFFFF",
                    activebackground="#1E40AF",
                    activeforeground="#FFFFFF",
                    font=("Helvetica", 10, "bold"),
                )
            else:
                btn.config(
                    bg="#E2E8F0",
                    fg="#334155",
                    activebackground="#CBD5E1",
                    activeforeground="#0F172A",
                    font=("Helvetica", 10, "normal"),
                )

    def refresh_product_buttons():
        """Update every product button with its name, tier price, and count."""
        active_tier = current_tier[0]
        for pkg_id, info in packages.items():
            price = info[active_tier]
            qty = selected_quantities.get(pkg_id, 0)
            btn_prod = product_buttons[pkg_id]
            btn_minus = minus_buttons[pkg_id]

            if price is None:
                btn_prod.config(
                    text=f"{info['name']}\nNot available",
                    state="disabled",
                    bg="#E2E8F0",
                    fg="#94A3B8",
                    disabledforeground="#94A3B8",
                    relief="flat",
                    font=("Helvetica", 10, "normal"),
                )
                btn_minus.config(
                    state="disabled",
                    bg="#E2E8F0",
                    fg="#94A3B8",
                    relief="flat",
                )
            else:
                if qty > 0:
                    btn_prod.config(
                        text=f"{info['name']}\n${price:.2f}  •  x{qty}",
                        state="normal",
                        bg="#DCFCE7",
                        fg="#166534",
                        activebackground="#BBF7D0",
                        activeforeground="#14532D",
                        relief="groove",
                        font=("Helvetica", 10, "bold"),
                    )
                    btn_minus.config(
                        state="normal",
                        bg="#DC2626",
                        fg="#FFFFFF",
                        relief="raised",
                    )
                else:
                    btn_prod.config(
                        text=f"{info['name']}\n${price:.2f}",
                        state="normal",
                        bg="#FFFFFF",
                        fg="#0F172A",
                        activebackground="#F1F5F9",
                        activeforeground="#0F172A",
                        relief="groove",
                        font=("Helvetica", 10, "normal"),
                    )
                    btn_minus.config(
                        state="disabled",
                        bg="#E2E8F0",
                        fg="#94A3B8",
                        relief="flat",
                    )

    def update_totals():
        """Calculate and display subtotal, combo discount, and totals."""
        active_tier = current_tier[0]

        # Remove selected items that are not available in the newly chosen tier.
        removed_names = []
        for pkg_id in list(selected_quantities.keys()):
            if packages[pkg_id][active_tier] is None:
                removed_names.append(packages[pkg_id]["name"])
                selected_quantities.pop(pkg_id)

        if len(removed_names) > 0:
            refresh_product_buttons()

        try:
            rate = float(ent_rate.get())
            if rate <= 0:
                raise ValueError
        except ValueError:
            lbl_status.config(
                text="Error: Enter a valid exchange rate greater than 0.",
                fg="#DC2626",
            )
            return

        subtotal = calculate_subtotal(packages, selected_quantities, active_tier)
        discount = calculate_combo_discount(selected_quantities, active_tier)
        total_usd = round(subtotal - discount, 2)
        total_bs = convert_currency(total_usd, rate)

        summary_list = []
        for pkg_id, qty in selected_quantities.items():
            summary_list.append(f"{qty}x {packages[pkg_id]['name']}")

        if len(summary_list) == 0:
            lbl_items.config(text="Selected: None")
        else:
            lbl_items.config(text="Selected: " + ", ".join(summary_list))

        lbl_result.config(
            text=(
                f"Subtotal: ${subtotal:.2f}   |   "
                f"Combo Discount: -${discount:.2f}   |   "
                f"TOTAL: ${total_usd:.2f} ({total_bs:.2f} Bs)"
            )
        )

        if len(removed_names) > 0:
            lbl_status.config(
                text="Notice: Removed items unavailable in this tier: "
                + ", ".join(removed_names),
                fg="#B45309",
            )
        else:
            lbl_status.config(text="")

    def clear_action():
        """Clear all selected services and reset totals."""
        selected_quantities.clear()
        refresh_product_buttons()
        update_totals()

    btn_apply_rate.config(command=update_totals)
    btn_clear.config(command=clear_action)

    # Initialize buttons and totals when the window opens.
    refresh_tier_buttons()
    refresh_product_buttons()
    update_totals()


if __name__ == "__main__":
    main()