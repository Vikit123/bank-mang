


from flask import Flask, request, jsonify, render_template_string
import os

app = Flask(__name__)
DATA_FILE = "bank_data.txt"

# -------------------- Bank Logic --------------------
class BankAccount:
    def __init__(self, acc_no, name, balance):
        self.acc_no = acc_no
        self.name = name
        self.balance = float(balance)

    def to_dict(self):
        return {
            "acc_no": self.acc_no,
            "name": self.name,
            "balance": self.balance
        }


class BankSystem:
    def __init__(self, filename):
        self.filename = filename
        self.accounts = {}
        self.load_data()

    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r") as f:
                for line in f:
                    acc_no, name, balance = line.strip().split(",")
                    self.accounts[acc_no] = BankAccount(acc_no, name, balance)

    def save_data(self):
        with open(self.filename, "w") as f:
            for acc in self.accounts.values():
                f.write(f"{acc.acc_no},{acc.name},{acc.balance}\n")

    def generate_acc_no(self):
        if not self.accounts:
            return "1001"
        return str(int(max(self.accounts.keys())) + 1)

    def create_account(self, name, deposit):
        acc_no = self.generate_acc_no()
        self.accounts[acc_no] = BankAccount(acc_no, name, deposit)
        self.save_data()
        return self.accounts[acc_no]

    def deposit(self, acc_no, amount):
        if acc_no in self.accounts:
            self.accounts[acc_no].balance += amount
            self.save_data()
            return True
        return False

    def withdraw(self, acc_no, amount):
        if acc_no in self.accounts and self.accounts[acc_no].balance >= amount:
            self.accounts[acc_no].balance -= amount
            self.save_data()
            return True
        return False


bank = BankSystem(DATA_FILE)

# -------------------- API Routes --------------------
@app.route("/api/accounts", methods=["GET"])
def get_accounts():
    return jsonify([acc.to_dict() for acc in bank.accounts.values()])


@app.route("/api/create", methods=["POST"])
def create_account():
    data = request.json
    try:
        name = data["name"]
        deposit = float(data["deposit"])
        if deposit < 0:
            return jsonify({"error": "Invalid deposit"}), 400
        acc = bank.create_account(name, deposit)
        return jsonify(acc.to_dict())
    except:
        return jsonify({"error": "Invalid input"}), 400


@app.route("/api/deposit", methods=["POST"])
def deposit():
    data = request.json
    if bank.deposit(data["acc_no"], float(data["amount"])):
        return jsonify({"message": "Deposit successful"})
    return jsonify({"error": "Deposit failed"}), 400


@app.route("/api/withdraw", methods=["POST"])
def withdraw():
    data = request.json
    if bank.withdraw(data["acc_no"], float(data["amount"])):
        return jsonify({"message": "Withdraw successful"})
    return jsonify({"error": "Insufficient balance"}), 400


# -------------------- Dashboard UI --------------------
@app.route("/")
def dashboard():
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>Bank Dashboard</title>
<style>
body { font-family: Arial; background: linear-gradient(to right, #dbeafe, #c7d2fe); padding: 30px; }
.container { max-width: 900px; margin: auto; }
.card { background: white; padding: 20px; border-radius: 15px; margin-bottom: 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
button { padding: 8px 15px; border: none; border-radius: 8px; cursor: pointer; margin-top: 5px; }
input { padding: 8px; margin: 5px 0; width: 100%; }
.account { border-top: 1px solid #eee; padding-top: 10px; margin-top: 10px; }
</style>
</head>
<body>
<div class="container">
<h1>🏦 Bank Management Dashboard</h1>

<div class="card">
<h2>Create Account</h2>
<input id="name" placeholder="Customer Name">
<input id="deposit" type="number" placeholder="Initial Deposit">
<button onclick="createAccount()">Create</button>
</div>

<div class="card">
<h2>All Accounts</h2>
<div id="accounts"></div>
</div>

</div>

<script>
async function fetchAccounts() {
  const res = await fetch('/api/accounts');
  const data = await res.json();
  const container = document.getElementById('accounts');
  container.innerHTML = '';
  data.forEach(acc => {
    container.innerHTML += `
      <div class="account">
        <b>${acc.name}</b> (Acc No: ${acc.acc_no})<br>
        Balance: ₹${acc.balance}<br>
        <button onclick="deposit('${acc.acc_no}')">Deposit</button>
        <button onclick="withdraw('${acc.acc_no}')">Withdraw</button>
      </div>
    `;
  });
}

async function createAccount() {
  const name = document.getElementById('name').value;
  const deposit = document.getElementById('deposit').value;
  await fetch('/api/create', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({name, deposit})
  });
  fetchAccounts();
}

async function deposit(acc_no) {
  const amount = prompt("Enter deposit amount:");
  await fetch('/api/deposit', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({acc_no, amount})
  });
  fetchAccounts();
}

async function withdraw(acc_no) {
  const amount = prompt("Enter withdraw amount:");
  await fetch('/api/withdraw', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({acc_no, amount})
  });
  fetchAccounts();
}

fetchAccounts();
</script>

</body>
</html>
    """)


if __name__ == "__main__":
    app.run(debug=True)
