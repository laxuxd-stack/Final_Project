import tkinter as tk
from tkinter import Frame, Label, Button, Entry, Radiobutton, Listbox, Scrollbar
from quote_logic import (
    load_packages,
    calculate_subtotal,
    calculate_combo_discount,
    convert_currency,
    save_quote_to_csv,
    format_quote_message,
    find_client_subscriptions,
    update_client_row_month,
)


def main():
    """Start the Streaming Quote Calculator window."""
    try:
        packages = load_packages("packages.csv")
    except FileNotFoundError:
        print("Error: packages.csv was not found.")
        return

    root = tk.Tk()
    root.title("Streaming Quote Calculator")

    frm_main = Frame(root)
    frm_main.pack(padx=12, pady=12, fill=tk.BOTH, expand=1)

    setup_main(frm_main, packages)
    frm_main.mainloop()


def setup_main(frm, packages):
    """Build the calculator and renewal interface."""
    package_ids = list(packages.keys())
    selected_quantities = {}
    renewal_matches = []
    clients_file = "clients_sample.csv"

    # --- SECTION 1: PRICE TIER AND EXCHANGE RATE ---
    frm_top = Frame(frm)
    frm_top.grid(row=0, column=0, sticky="w", pady=(0, 8))

    Label(frm_top, text="Price Tier:").grid(row=0, column=0, padx=(0, 6))
    tier_var = tk.StringVar(value="standard_bcv")

    rb_std_bcv = Radiobutton(frm_top, text="Standard BCV", variable=tier_var, value="standard_bcv")
    rb_std_bcv.grid(row=0, column=1, padx=4)
    rb_std_cry = Radiobutton(frm_top, text="Standard Crypto", variable=tier_var, value="standard_crypto")
    rb_std_cry.grid(row=0, column=2, padx=4)
    rb_res_bcv = Radiobutton(frm_top, text="Reseller BCV", variable=tier_var, value="reseller_bcv")
    rb_res_bcv.grid(row=0, column=3, padx=4)
    rb_res_cry = Radiobutton(frm_top, text="Reseller Crypto", variable=tier_var, value="reseller_crypto")
    rb_res_cry.grid(row=0, column=4, padx=4)

    Label(frm_top, text="Rate (Bs/$):").grid(row=0, column=5, padx=(12, 4))
    ent_rate = Entry(frm_top, width=8)
    ent_rate.insert(0, "50.00")
    ent_rate.grid(row=0, column=6, padx=(0, 4))

    btn_rate = Button(frm_top, text="Apply")
    btn_rate.grid(row=0, column=7)

    # --- SECTION 2: SERVICES LIST ---
    frm_catalog = Frame(frm)
    frm_catalog.grid(row=1, column=0, sticky="w", pady=(0, 8))

    Label(frm_catalog, text="Services (select one and click Add or Remove):").grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 4)
    )

    lst_catalog = Listbox(frm_catalog, width=46, height=11, exportselection=False)
    lst_catalog.grid(row=1, column=0, sticky="w")

    scr_catalog = Scrollbar(frm_catalog, orient="vertical", command=lst_catalog.yview)
    scr_catalog.grid(row=1, column=1, sticky="ns")
    lst_catalog.config(yscrollcommand=scr_catalog.set)

    frm_item_btns = Frame(frm_catalog)
    frm_item_btns.grid(row=1, column=2, padx=(10, 0), sticky="n")

    btn_add = Button(frm_item_btns, text="Add (+1)", width=12, bg="lightgreen")
    btn_add.grid(row=0, column=0, pady=3)
    btn_remove = Button(frm_item_btns, text="Remove (-1)", width=12, bg="lightcoral")
    btn_remove.grid(row=1, column=0, pady=3)
    btn_clear = Button(frm_item_btns, text="Clear All", width=12)
    btn_clear.grid(row=2, column=0, pady=3)

    # --- SECTION 3: SUMMARY, COPY, AND SAVE ---
    frm_summary = Frame(frm)
    frm_summary.grid(row=2, column=0, sticky="w", pady=(0, 10))

    lbl_selected = Label(frm_summary, text="Selected: None", wraplength=540, justify="left")
    lbl_selected.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 4))

    lbl_totals = Label(
        frm_summary,
        text="Subtotal: $0.00 | Discount: -$0.00 | TOTAL: $0.00 (0.00 Bs)",
        fg="darkgreen",
    )
    lbl_totals.grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 6))

    Label(frm_summary, text="Client Name:").grid(row=2, column=0, sticky="w", padx=(0, 4))
    ent_client = Entry(frm_summary, width=24)
    ent_client.grid(row=2, column=1, padx=(0, 8))

    btn_copy = Button(frm_summary, text="Copy Message", bg="lightblue")
    btn_copy.grid(row=2, column=2, padx=(0, 6))
    btn_save = Button(frm_summary, text="Save Quote", bg="lightgreen")
    btn_save.grid(row=2, column=3)

    lbl_status = Label(frm_summary, text="", fg="red")
    lbl_status.grid(row=3, column=0, columnspan=4, sticky="w", pady=(4, 0))

    # --- SECTION 4: CLIENT RENEWALS ---
    frm_renewals = Frame(frm)
    frm_renewals.grid(row=3, column=0, sticky="w", pady=(4, 0))

    Label(frm_renewals, text="Client Renewals (Name or Phone):").grid(
        row=0, column=0, sticky="w", padx=(0, 6)
    )
    ent_search = Entry(frm_renewals, width=22)
    ent_search.grid(row=0, column=1, padx=(0, 6))

    btn_search = Button(frm_renewals, text="Search Client")
    btn_search.grid(row=0, column=2)

    lst_renewals = Listbox(frm_renewals, width=56, height=4, exportselection=False)
    lst_renewals.grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 4))

    frm_ren_btns = Frame(frm_renewals)
    frm_ren_btns.grid(row=1, column=3, padx=(8, 0), sticky="n", pady=(6, 0))

    btn_plus_month = Button(frm_ren_btns, text="+1 Month", width=10, bg="lightgreen")
    btn_plus_month.grid(row=0, column=0, pady=2)
    btn_minus_month = Button(frm_ren_btns, text="-1 Month", width=10, bg="lightcoral")
    btn_minus_month.grid(row=1, column=0, pady=2)

    lbl_renewal_status = Label(
        frm_renewals,
        text="Search a client, select one row, and click +1 Month or -1 Month.",
    )
    lbl_renewal_status.grid(row=2, column=0, columnspan=4, sticky="w")

    # --- FUNCTIONS ---
    def refresh_catalog():
        """Update the list of services with prices and quantities."""
        selection = lst_catalog.curselection()
        if len(selection) > 0:
            saved_index = selection[0]
        else:
            saved_index = None

        active_tier = tier_var.get()
        lst_catalog.delete(0, tk.END)

        for pkg_id in package_ids:
            info = packages[pkg_id]
            price = info[active_tier]
            qty = selected_quantities.get(pkg_id, 0)

            if price is None:
                line = f"{info['name']} - Not available"
            elif qty > 0:
                line = f"{info['name']} - ${price:.2f}  [x{qty}]"
            else:
                line = f"{info['name']} - ${price:.2f}"

            lst_catalog.insert(tk.END, line)

        if saved_index is not None:
            lst_catalog.selection_set(saved_index)
            lst_catalog.see(saved_index)

    def get_rate():
        """Read and check the exchange rate input."""
        try:
            rate = float(ent_rate.get())
            if rate <= 0:
                raise ValueError
            return rate
        except ValueError:
            lbl_status.config(text="Enter a valid rate greater than 0.", fg="red")
            return None

    def update_totals():
        """Calculate and show subtotal, discount, and totals."""
        active_tier = tier_var.get()

        # Remove items not available in this tier.
        removed = []
        for pkg_id in list(selected_quantities.keys()):
            if packages[pkg_id][active_tier] is None:
                removed.append(packages[pkg_id]["name"])
                selected_quantities.pop(pkg_id)

        if len(removed) > 0:
            refresh_catalog()

        rate = get_rate()
        if rate is None:
            return

        subtotal = calculate_subtotal(packages, selected_quantities, active_tier)
        discount = calculate_combo_discount(selected_quantities, active_tier)
        total_usd = round(subtotal - discount, 2)
        total_bs = convert_currency(total_usd, rate)

        summary_list = []
        for pkg_id, qty in selected_quantities.items():
            summary_list.append(f"{qty}x {packages[pkg_id]['name']}")

        if len(summary_list) == 0:
            lbl_selected.config(text="Selected: None")
        else:
            lbl_selected.config(text="Selected: " + ", ".join(summary_list))

        lbl_totals.config(
            text=(
                f"Subtotal: ${subtotal:.2f} | "
                f"Discount: -${discount:.2f} | "
                f"TOTAL: ${total_usd:.2f} ({total_bs:.2f} Bs)"
            )
        )

        if len(removed) > 0:
            lbl_status.config(text="Removed unavailable: " + ", ".join(removed), fg="orange")
        else:
            lbl_status.config(text="")

    def on_tier_change():
        """Update list and totals when price tier changes."""
        refresh_catalog()
        update_totals()

    def add_service():
        """Add 1 unit of the selected service."""
        selection = lst_catalog.curselection()
        if len(selection) == 0:
            lbl_status.config(text="Select a service from the list first.", fg="red")
            return

        pkg_id = package_ids[selection[0]]
        if packages[pkg_id][tier_var.get()] is None:
            lbl_status.config(text="Service not available in this tier.", fg="red")
            return

        if pkg_id in selected_quantities:
            selected_quantities[pkg_id] += 1
        else:
            selected_quantities[pkg_id] = 1

        refresh_catalog()
        update_totals()

    def remove_service():
        """Remove 1 unit of the selected service."""
        selection = lst_catalog.curselection()
        if len(selection) == 0:
            lbl_status.config(text="Select a service from the list first.", fg="red")
            return

        pkg_id = package_ids[selection[0]]
        if pkg_id in selected_quantities:
            selected_quantities[pkg_id] -= 1
            if selected_quantities[pkg_id] <= 0:
                selected_quantities.pop(pkg_id)

        refresh_catalog()
        update_totals()

    def clear_all():
        """Clear selected services and client name."""
        selected_quantities.clear()
        ent_client.delete(0, tk.END)
        refresh_catalog()
        update_totals()

    def copy_message():
        """Create the quote message and copy it to the clipboard."""
        if len(selected_quantities) == 0:
            lbl_status.config(text="Select at least one service first.", fg="red")
            return

        rate = get_rate()
        if rate is None:
            return

        active_tier = tier_var.get()
        subtotal = calculate_subtotal(packages, selected_quantities, active_tier)
        discount = calculate_combo_discount(selected_quantities, active_tier)
        total_usd = round(subtotal - discount, 2)
        total_bs = convert_currency(total_usd, rate)

        msg = format_quote_message(
            packages, selected_quantities, active_tier,
            subtotal, discount, total_usd, total_bs, rate
        )

        frm.clipboard_clear()
        frm.clipboard_append(msg)
        frm.update()
        lbl_status.config(text="Message copied to clipboard.", fg="darkgreen")

    def save_quote():
        """Save the current quote to quotes_history.csv."""
        if len(selected_quantities) == 0:
            lbl_status.config(text="Select at least one service first.", fg="red")
            return

        rate = get_rate()
        if rate is None:
            return

        active_tier = tier_var.get()
        subtotal = calculate_subtotal(packages, selected_quantities, active_tier)
        discount = calculate_combo_discount(selected_quantities, active_tier)
        total_usd = round(subtotal - discount, 2)
        total_bs = convert_currency(total_usd, rate)

        client_name = ent_client.get().strip()
        if client_name == "":
            client_name = "Walk-in Client"

        summary_list = []
        for pkg_id, qty in selected_quantities.items():
            summary_list.append(f"{qty}x {packages[pkg_id]['name']}")

        save_quote_to_csv(
            "quotes_history.csv", client_name, active_tier,
            subtotal, discount, total_usd, total_bs, ", ".join(summary_list)
        )
        lbl_status.config(text=f"Quote saved for {client_name}.", fg="darkgreen")

    def search_client():
        """Search clients_sample.csv and show matching rows."""
        renewal_matches.clear()
        lst_renewals.delete(0, tk.END)

        query = ent_search.get().strip()
        if query == "":
            lbl_renewal_status.config(text="Enter a name or phone number.", fg="red")
            return

        try:
            matches = find_client_subscriptions(clients_file, query)
        except FileNotFoundError:
            lbl_renewal_status.config(text=f"File not found: {clients_file}", fg="red")
            return

        if len(matches) == 0:
            lbl_renewal_status.config(text=f"No client found for '{query}'.", fg="red")
            return

        for item in matches:
            renewal_matches.append(item)
            row_text = (
                f"{item['name']} ({item['phone']}) | "
                f"{item['service']} | Date: {item['payment_date']}"
            )
            lst_renewals.insert(tk.END, row_text)

        lbl_renewal_status.config(
            text=f"Found {len(matches)} row(s). Select one and click +1 or -1 Month.",
            fg="black",
        )

    def change_month(month_change):
        """Update the selected row by +1 or -1 month."""
        selection = lst_renewals.curselection()
        if len(selection) == 0:
            lbl_renewal_status.config(text="Select a client row first.", fg="red")
            return

        idx = selection[0]
        row_index = renewal_matches[idx]["row_index"]
        new_date = update_client_row_month(clients_file, row_index, month_change)

        if new_date is None:
            lbl_renewal_status.config(text="Could not update date.", fg="red")
            return

        search_client()
        lst_renewals.selection_set(idx)
        lbl_renewal_status.config(text=f"Updated date to {new_date}.", fg="darkgreen")

    def add_month():
        """Add 1 month to the selected client row."""
        change_month(1)

    def subtract_month():
        """Subtract 1 month from the selected client row."""
        change_month(-1)

    # Connect widgets to functions.
    rb_std_bcv.config(command=on_tier_change)
    rb_std_cry.config(command=on_tier_change)
    rb_res_bcv.config(command=on_tier_change)
    rb_res_cry.config(command=on_tier_change)
    btn_rate.config(command=update_totals)
    btn_add.config(command=add_service)
    btn_remove.config(command=remove_service)
    btn_clear.config(command=clear_all)
    btn_copy.config(command=copy_message)
    btn_save.config(command=save_quote)
    btn_search.config(command=search_client)
    btn_plus_month.config(command=add_month)
    btn_minus_month.config(command=subtract_month)

    # Initial display.
    refresh_catalog()
    update_totals()


if __name__ == "__main__":
    main()