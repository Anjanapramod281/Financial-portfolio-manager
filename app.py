from flask import Flask, render_template, request, redirect, url_for, session, flash
import MySQLdb
from datetime import timedelta

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.permanent_session_lifetime = timedelta(days=1)

# MySQL configuration
app.config['MYSQL_HOST'] = '127.0.0.1'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Goodluck123#'  # Use your actual MySQL password here
app.config['MYSQL_DB'] = 'portfolio_manager'

# Connect to MySQL
db = MySQLdb.connect(
    host=app.config['MYSQL_HOST'],
    user=app.config['MYSQL_USER'],
    password=app.config['MYSQL_PASSWORD'],
    db=app.config['MYSQL_DB']
)
cursor = db.cursor()

# Home route (redirect to login)
@app.route('/')
def home():
    return redirect(url_for('login'))

# Signup route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (username, email, password))
        db.commit()
        flash("Signup successful! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('signup.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cursor.execute("SELECT user_id FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        if user:
            session['user_id'] = user[0]
            session['email'] = email
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials", "danger")
    return render_template('login.html')

# Logout route
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# Dashboard route
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    cursor.execute("SELECT portfolio_id, portfolio_name FROM portfolios WHERE user_id = %s", (user_id,))
    portfolios = cursor.fetchall()
    portfolio_list = [{'portfolio_id': p[0], 'portfolio_name': p[1]} for p in portfolios]

    return render_template('dashboard.html', portfolios=portfolio_list)


# Add portfolio route
@app.route('/add_portfolio', methods=['GET', 'POST'])
def add_portfolio():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['portfolio_name']
        user_id = session['user_id']
        cursor.execute("INSERT INTO portfolios (user_id, portfolio_name) VALUES (%s, %s)", (user_id, name))
        db.commit()
        return redirect(url_for('dashboard'))

    return render_template('add_portfolio.html')


# Delete portfolio route
@app.route('/delete_portfolio', methods=['GET', 'POST'])
def delete_portfolio():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        portfolio_id = request.form['portfolio_id']
        cursor.execute("DELETE FROM portfolios WHERE portfolio_id = %s AND user_id = %s", (portfolio_id, session['user_id']))
        db.commit()
        flash("Portfolio deleted successfully!", "success")
        return redirect(url_for('dashboard'))

    cursor.execute("SELECT portfolio_id, portfolio_name FROM portfolios WHERE user_id = %s", (session['user_id'],))
    portfolios = cursor.fetchall()
    return render_template('delete_portfolio.html', portfolios=portfolios)

# Delete account route
@app.route('/delete_account')
def delete_account():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
    db.commit()
    session.clear()
    flash("Account deleted successfully.", "info")
    return redirect(url_for('signup'))

# Show charts route (for investments overview)
@app.route('/show_charts')
def show_charts():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Dummy data for assets, later replace this with actual data
    data = [
        {'asset': 'Stocks', 'value': 5000},
        {'asset': 'Crypto', 'value': 2000},
        {'asset': 'Mutual Funds', 'value': 3000}
    ]
    return render_template('charts.html', data=data)

# Create Asset route
@app.route('/add_asset/<int:portfolio_id>', methods=['GET', 'POST'])
def add_asset(portfolio_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        asset_name = request.form['asset_name']
        symbol = request.form['symbol']
        asset_type = request.form['asset_type']
        quantity = request.form['quantity']

        cursor.execute("INSERT INTO assets (asset_name, symbol, asset_type) VALUES (%s, %s, %s)",
                       (asset_name, symbol, asset_type))
        db.commit()
        asset_id = cursor.lastrowid

        cursor.execute("INSERT INTO portfolio_assets (portfolio_id, asset_id, quantity) VALUES (%s, %s, %s)",
                       (portfolio_id, asset_id, quantity))
        db.commit()

        return redirect(url_for('view_assets', portfolio_id=portfolio_id))

    return render_template('add_asset.html', portfolio_id=portfolio_id)



# View Assets route
# Route to add assets to a portfolio
@app.route('/add_asset_to_portfolio/<int:portfolio_id>', methods=['GET', 'POST'])
def add_asset_to_portfolio(portfolio_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']

    # Fetch available assets from the database
    cursor.execute("SELECT asset_id, asset_name, asset_type, symbol FROM assets")
    assets = cursor.fetchall()

    if request.method == 'POST':
        asset_id = request.form['asset_id']
        quantity = request.form['quantity']

        # Insert asset into the portfolio_assets table
        cursor.execute("INSERT INTO portfolio_assets (portfolio_id, asset_id, quantity) VALUES (%s, %s, %s)",
                       (portfolio_id, asset_id, quantity))
        db.commit()

        flash("Asset successfully added to the portfolio!", "success")
        return redirect(url_for('view_assets', portfolio_id=portfolio_id))

    return render_template('add_asset.html', assets=assets, portfolio_id=portfolio_id)


# Route to view assets of a specific portfolio
@app.route('/view_assets/<int:portfolio_id>')
def view_assets(portfolio_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Get individual asset entries
    cursor.execute("""
        SELECT a.asset_name, a.symbol, a.asset_type, pa.quantity
        FROM portfolio_assets pa
        JOIN assets a ON pa.asset_id = a.asset_id
        WHERE pa.portfolio_id = %s
    """, (portfolio_id,))
    assets = cursor.fetchall()

    # Get total quantity
    cursor.execute("""
        SELECT SUM(quantity) FROM portfolio_assets WHERE portfolio_id = %s
    """, (portfolio_id,))
    total_quantity = cursor.fetchone()[0] or 0

    return render_template('view_assets.html', assets=assets, portfolio_id=portfolio_id, total_quantity=total_quantity)



if __name__ == '__main__':
    app.run(debug=True)
