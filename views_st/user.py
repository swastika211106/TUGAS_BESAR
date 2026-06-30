import streamlit as st
import pandas as pd
from utils import load, save, next_id

def show():
    st.title("Manajemen Pengguna")
    
    # Hanya admin yang boleh menambah user (Opsional, tapi disarankan)
    if st.session_state['user'].get('role', '').lower() != 'admin':
        st.warning("Hanya Administrator yang dapat mengelola pengguna.")
        return

    # Memuat seluruh data pengguna dari database
    items = load('users')

    # Blok form untuk menambahkan akun pengguna baru ke dalam sistem
    with st.expander("Tambah Pengguna Baru"):
        with st.form("form_user"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            fullname = st.text_input("Nama Lengkap")
            role = st.selectbox("Peran (Role)", ["Admin", "Manajemen", "Kasir"])
            
            submit = st.form_submit_button("Simpan")
            if submit:
                if username and password:
                    # Validasi: cek apakah username sudah digunakan pengguna lain
                    # Cek unik
                    if any(u['username'] == username for u in items):
                        st.error("Username sudah digunakan!")
                    else:
                        new_item = {
                            'id': next_id(items),
                            'username': username,
                            'password': password,
                            'fullName': fullname,
                            'role': role
                        }
                        items.append(new_item)
                        save('users', items)
                        st.success(f"Pengguna {username} berhasil ditambahkan!")
                        st.rerun()
                else:
                    st.error("Username dan Password wajib diisi!")

    if items:
        # Menyembunyikan kolom password sebelum data ditampilkan ke tabel (keamanan data)
        # Hide password before showing
        display_items = [{k: v for k, v in i.items() if k != 'password'} for i in items]
        cols = {
            "username": "Username",
            "fullName": "Nama Lengkap",
            "role": "Role"
        }
        from utils_table import render_animated_table
        render_animated_table(display_items, cols)
        
        st.markdown("### Aksi")
        del_opts = {f"{i['username']} - {i['fullName']}": i['username'] for i in items}
        to_delete_label = st.selectbox("Pilih Pengguna untuk Dihapus", options=[""] + list(del_opts.keys()))
        if st.button("Hapus"):
            if to_delete_label:
                to_delete = del_opts[to_delete_label]
                # Mencegah user menghapus akun miliknya sendiri yang sedang aktif/login
                if to_delete == st.session_state['user']['username']:
                    st.error("Anda tidak bisa menghapus akun sendiri!")
                else:
                    items = [i for i in items if i['username'] != to_delete]
                    save('users', items)
                    st.success("Pengguna dihapus!")
                    st.rerun()
