import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime

API_URL = "http://backend:8000/api"

def login(username, password):
    response = requests.post(f"{API_URL}/auth/login", data={"username": username, "password": password})
    if response.status_code == 200:
        return response.json()["access_token"]
    return None

def fetch_me(token):
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{API_URL}/auth/me", headers=headers)
    if r.status_code == 200:
        return r.json()
    return None

def main():
    st.set_page_config(page_title="Library Management System", layout="wide")
    
    if "token" not in st.session_state:
        st.session_state.token = None
    if "role" not in st.session_state:
        st.session_state.role = None
    if "username" not in st.session_state:
        st.session_state.username = None
    
    if st.session_state.token is None:
        st.title("Library Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            token = login(username, password)
            if token:
                me = fetch_me(token)
                if me:
                    st.session_state.token = token
                    st.session_state.role = me["role"]
                    st.session_state.username = me["username"]
                    st.rerun()
                else:
                    st.error("Failed to fetch user profile")
            else:
                st.error("Invalid credentials")
        
        st.subheader("Register")
        new_user = st.text_input("New Username")
        new_email = st.text_input("Email")
        new_pwd = st.text_input("New Password", type="password")
        role = st.selectbox("Role", ["Student", "Librarian", "Administrator"])
        if st.button("Register"):
            resp = requests.post(f"{API_URL}/auth/register", json={
                "username": new_user, "email": new_email, "password": new_pwd, "role": role
            })
            if resp.status_code == 200:
                st.success("Registered successfully. Please login.")
            else:
                st.error(f"Error registering user: {resp.text}")
    else:
        # Authenticated UI
        headers = {"Authorization": f"Bearer {st.session_state.token}"}
        
        st.sidebar.title(f"Welcome, {st.session_state.username}")
        st.sidebar.write(f"Role: {st.session_state.role}")
        st.sidebar.divider()
        
        pages = ["Catalog", "My Transactions", "Reports"]
        if st.session_state.role in ["Administrator", "Librarian"]:
            pages.append("Manage Books")
        if st.session_state.role == "Administrator":
            pages.append("User Management")
            
        page = st.sidebar.radio("Navigation", pages)
        
        if st.sidebar.button("Logout"):
            st.session_state.token = None
            st.session_state.role = None
            st.session_state.username = None
            st.rerun()

        if page == "Catalog":
            st.title("Book Catalog")
            search_query = st.text_input("Search by title, author, or ISBN")
            
            books_resp = requests.get(f"{API_URL}/books/", params={"search": search_query}, headers=headers)
            if books_resp.status_code == 200:
                books = books_resp.json()
                if books:
                    for book in books:
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"**{book['title']}** by {book['author']}")
                            st.write(f"ISBN: {book['isbn']} | Publisher: {book['publisher']} ({book['year_of_publication']})")
                            st.write(f"Available: {'Yes' if book['is_available'] else 'No'}")
                        with col2:
                            if book['is_available']:
                                if st.button("Borrow", key=f"borrow_{book['isbn']}"):
                                    r = requests.post(f"{API_URL}/transactions/borrow", json={"isbn": book['isbn']}, headers=headers)
                                    if r.status_code == 200:
                                        st.success("Borrowed!")
                                        st.rerun()
                                    else:
                                        st.error(r.json().get("detail", "Error"))
                            else:
                                if st.button("Reserve", key=f"res_{book['isbn']}"):
                                    r = requests.post(f"{API_URL}/reservations/", json={"isbn": book['isbn']}, headers=headers)
                                    if r.status_code == 200:
                                        st.success("Reserved!")
                                    else:
                                        st.error(r.json().get("detail", "Error"))
                        st.divider()

        elif page == "My Transactions":
            st.title("My Transactions")
            trans_resp = requests.get(f"{API_URL}/transactions/history", headers=headers)
            if trans_resp.status_code == 200:
                history = trans_resp.json()
                for t in history:
                    st.write(f"Book ISBN: {t['book_isbn']} | Status: {t['status']} | Due: {t['due_date']}")
                    if t['status'] == "borrowed":
                        if st.button("Return", key=f"ret_{t['book_isbn']}"):
                            r = requests.post(f"{API_URL}/transactions/return", json={"isbn": t['book_isbn']}, headers=headers)
                            if r.status_code == 200:
                                st.success("Returned!")
                                st.rerun()
            
            st.title("My Reservations")
            res_resp = requests.get(f"{API_URL}/reservations/", headers=headers)
            if res_resp.status_code == 200:
                reservations = res_resp.json()
                for r in reservations:
                    st.write(f"Book ISBN: {r['book_isbn']} | Status: {r['status']} | Date: {r['reservation_date']}")

        elif page == "Manage Books":
            st.title("Manage Books")
            tab1, tab2, tab3 = st.tabs(["Add Book", "Update Book", "Search & Delete"])
            
            with tab1:
                st.subheader("Add a New Book")
                with st.form("add_book_form"):
                    isbn = st.text_input("ISBN")
                    title = st.text_input("Title")
                    author = st.text_input("Author")
                    year = st.text_input("Publication Year")
                    publisher = st.text_input("Publisher")
                    submitted = st.form_submit_button("Add Book")
                    if submitted:
                        payload = {
                            "isbn": isbn, "title": title, "author": author, 
                            "year_of_publication": year, "publisher": publisher
                        }
                        r = requests.post(f"{API_URL}/books/", json=payload, headers=headers)
                        if r.status_code == 200:
                            st.success("Book added successfully!")
                        else:
                            st.error(f"Error: {r.text}")
                            
            with tab2:
                st.subheader("Update Book")
                uq = st.text_input("Search Book to Update")
                if uq:
                    ubr = requests.get(f"{API_URL}/books/", params={"search": uq}, headers=headers)
                    if ubr.status_code == 200:
                        ubooks = ubr.json()
                        for ub in ubooks:
                            with st.expander(f"Update: {ub['title']} (ISBN: {ub['isbn']})"):
                                with st.form(f"update_form_{ub['isbn']}"):
                                    utitle = st.text_input("Title", value=ub['title'])
                                    uauthor = st.text_input("Author", value=ub['author'] or "")
                                    uyear = st.text_input("Publication Year", value=ub['year_of_publication'] or "")
                                    upublisher = st.text_input("Publisher", value=ub['publisher'] or "")
                                    
                                    if st.form_submit_button("Update Book"):
                                        upayload = {
                                            "title": utitle,
                                            "author": uauthor,
                                            "year_of_publication": uyear,
                                            "publisher": upublisher
                                        }
                                        ur = requests.put(f"{API_URL}/books/{ub['isbn']}", json=upayload, headers=headers)
                                        if ur.status_code == 200:
                                            st.success("Book updated successfully!")
                                            st.rerun()
                                        else:
                                            st.error(f"Error: {ur.text}")

            with tab3:
                st.subheader("Delete Books")
                q = st.text_input("Search Book to Delete")
                if q:
                    br = requests.get(f"{API_URL}/books/", params={"search": q}, headers=headers)
                    if br.status_code == 200:
                        books = br.json()
                        for b in books:
                            col1, col2 = st.columns([4, 1])
                            col1.write(f"{b['title']} (ISBN: {b['isbn']})")
                            if col2.button("Delete", key=f"del_{b['isbn']}"):
                                dr = requests.delete(f"{API_URL}/books/{b['isbn']}", headers=headers)
                                if dr.status_code == 200:
                                    st.success("Deleted!")
                                    st.rerun()
                                else:
                                    st.error(dr.text)
                                    
        elif page == "User Management":
            st.title("User Management")
            r = requests.get(f"{API_URL}/users/", headers=headers)
            if r.status_code == 200:
                users = r.json()
                for u in users:
                    col1, col2 = st.columns([4, 1])
                    col1.write(f"**{u['username']}** | {u['email']} | Role: {u['role']}")
                    if col2.button("Delete", key=f"del_user_{u['id']}"):
                        dr = requests.delete(f"{API_URL}/users/{u['id']}", headers=headers)
                        if dr.status_code == 200:
                            st.success("Deleted!")
                            st.rerun()
                        else:
                            st.error(dr.text)
            else:
                st.error("Error fetching users or unauthorized.")

        elif page == "Reports":
            st.title("Reports & Analytics")
            
            st.write("Fetching reports...")
            
            # Monthly Borrowing Stats
            st.subheader("Monthly Borrowing Statistics")
            r_monthly = requests.get(f"{API_URL}/reports/monthly-stats", headers=headers)
            if r_monthly.status_code == 200:
                m_data = r_monthly.json()
                if m_data:
                    df_m = pd.DataFrame(m_data)
                    fig_m = px.line(df_m, x='month', y='count', title="Borrows per Month")
                    st.plotly_chart(fig_m, use_container_width=True)
                else:
                    st.write("No monthly data available.")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Most Borrowed Books")
                r = requests.get(f"{API_URL}/reports/most-borrowed", headers=headers)
                if r.status_code == 200:
                    data = r.json()
                    if data:
                        df = pd.DataFrame(data)
                        fig = px.bar(df, x='title', y='borrows', title="Top Borrowed Books")
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.write("No borrow data yet.")
                else:
                    st.error("You don't have permission to view reports or an error occurred.")

            with col2:
                st.subheader("Most Active Users")
                r2 = requests.get(f"{API_URL}/reports/active-users", headers=headers)
                if r2.status_code == 200:
                    data2 = r2.json()
                    if data2:
                        df2 = pd.DataFrame(data2)
                        fig2 = px.pie(df2, names='username', values='transactions', title="User Activity")
                        st.plotly_chart(fig2, use_container_width=True)
                    else:
                        st.write("No user activity yet.")

            st.subheader("Overdue Books")
            r3 = requests.get(f"{API_URL}/reports/overdue-books", headers=headers)
            if r3.status_code == 200:
                data3 = r3.json()
                if data3:
                    st.dataframe(pd.DataFrame(data3))
                else:
                    st.success("No overdue books!")
                    
            st.subheader("Currently Borrowed Books")
            r4 = requests.get(f"{API_URL}/reports/currently-borrowed", headers=headers)
            if r4.status_code == 200:
                data4 = r4.json()
                if data4:
                    st.dataframe(pd.DataFrame(data4))
                else:
                    st.info("No books are currently borrowed.")
            
if __name__ == "__main__":
    main()
