import threading
from datetime import datetime
from unittest.mock import patch

import streamlit as st

# bank.py calls Bank.main_menu() when imported, which would wait for terminal
# input. Answering "exit" lets the import finish without editing the file.
with patch("builtins.input", return_value="exit"):
    from bank import Bank


@st.cache_resource
def get_store():
    """History and lock shared by every browser session."""
    return {"history": {}, "lock": threading.Lock()}


store = get_store()


def record(username, kind, amount, details=""):
    store["history"].setdefault(username, []).append(
        {
            "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Type": kind,
            "Amount": amount,
            "Balance after": Bank.users[username].balance,
            "Details": details,
        }
    )


def finish(message):
    """Show a message after the page reruns, so the balance is up to date."""
    st.session_state.flash = message
    st.rerun()


def register(username, password):
    with store["lock"]:
        if not username or not password:
            st.error("Enter both a username and a password.")
        elif username in Bank.users:
            st.error("Username already exists. Please choose a different username.")
        else:
            Bank(username, password).register()
            st.success("Registration successful. You can now log in.")


def login(username, password):
    # Bank.login() opens the terminal menu, so the check is repeated here.
    account = Bank.users.get(username)
    if account and account.password == password:
        st.session_state.username = username
        finish("Login successful.")
    st.error("Invalid username or password.")


def deposit(account, amount):
    with store["lock"]:
        account.deposit(amount)
        record(account.username, "Deposit", amount)
    finish(f"Deposit of {amount} successful.")


def withdraw(account, amount):
    with store["lock"]:
        ok = amount <= account.balance
        if ok:
            account.withdraw(amount)
            record(account.username, "Withdrawal", -amount)
    if ok:
        finish(f"Withdrawal of {amount} successful.")
    st.error("Insufficient balance.")


def transfer(sender, recipient_name, amount):
    with store["lock"]:
        recipient = Bank.users.get(recipient_name)
        if recipient is None:
            error = "Recipient not found."
        elif recipient is sender:
            error = "You cannot transfer money to yourself."
        elif amount > sender.balance:
            error = "Insufficient balance."
        else:
            error = None
            sender.withdraw(amount)
            recipient.deposit(amount)
            record(sender.username, "Transfer out", -amount, f"To {recipient_name}")
            record(recipient_name, "Transfer in", amount, f"From {sender.username}")
    if error:
        st.error(error)
    else:
        finish(f"Transferred {amount} to {recipient_name}.")


def amount_input(key):
    return st.number_input("Amount", min_value=1, value=100, step=1, key=key)


st.set_page_config(page_title="Digital Bank", page_icon="🏦")
st.title("🏦 Digital Bank")

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

account = Bank.users.get(st.session_state.get("username"))

if account is None:
    login_tab, register_tab = st.tabs(["Log in", "Open an account"])

    with login_tab, st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            login(username.strip(), password)

    with register_tab, st.form("register", clear_on_submit=True):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Open account"):
            register(username.strip(), password)
else:
    with st.sidebar:
        st.write(f"Signed in as **{account.username}**")
        if st.button("Log out"):
            del st.session_state.username
            st.rerun()

    st.metric("Current balance", account.balance)
    deposit_tab, withdraw_tab, transfer_tab, history_tab = st.tabs(
        ["Deposit", "Withdraw", "Transfer", "History"]
    )

    with deposit_tab, st.form("deposit"):
        amount = amount_input("deposit_amount")
        if st.form_submit_button("Deposit"):
            deposit(account, amount)

    with withdraw_tab, st.form("withdraw"):
        amount = amount_input("withdraw_amount")
        if st.form_submit_button("Withdraw"):
            withdraw(account, amount)

    with transfer_tab, st.form("transfer"):
        recipient_name = st.text_input("Recipient username")
        amount = amount_input("transfer_amount")
        if st.form_submit_button("Transfer"):
            transfer(account, recipient_name.strip(), amount)

    with history_tab:
        rows = store["history"].get(account.username, [])
        if rows:
            st.dataframe(rows[::-1], hide_index=True)
        else:
            st.info("No transactions yet.")
