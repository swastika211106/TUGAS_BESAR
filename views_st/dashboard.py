import streamlit as st
import pandas as pd
from utils import load, format_rupiah

# Blok untuk menampilkan dialog (pop-up) detail data Master Barang beserta fungsi pencariannya
@st.dialog("📊 Detail Master Barang", width="large")
def show_detail_master(inventory):
    st.write("Tabel berikut menampilkan data lengkap stok dan master barang.")
    if inventory:
        search_q = st.text_input("🔍 Cari Barang...", key="sdm").lower()
        if search_q:
            inventory = [i for i in inventory if search_q in str(i.get('name', '')).lower() or search_q in str(i.get('code', '')).lower()]
        cols = {"code": "Kode", "name": "Nama", "stock": "Stok", "buyPrice": "Harga Beli", "sellPrice": "Harga Jual"}
        from utils_table import render_animated_table
        render_animated_table(inventory, cols)
    else:
        st.info("Belum ada data barang.")

# Blok untuk menampilkan dialog (pop-up) riwayat Barang Masuk beserta kolom pencarian transaksi
@st.dialog("📥 Detail Riwayat Barang Masuk", width="large")
def show_detail_masuk(barang_masuk):
    st.write("Tabel berikut menampilkan data lengkap riwayat pembelian / barang masuk.")
    if barang_masuk:
        search_q = st.text_input("🔍 Cari Transaksi...", key="s_masuk").lower()
        if search_q:
            barang_masuk = [i for i in barang_masuk if search_q in str(i.get('itemName', '')).lower() or search_q in str(i.get('transactionId', '')).lower()]
        cols = {"date": "Tanggal", "itemName": "Barang", "supplier": "Supplier", "quantity": "Qty", "buyPrice": "Total Nilai"}
        from utils_table import render_animated_table
        render_animated_table(barang_masuk, cols)
    else:
        st.info("Belum ada data barang masuk.")

# Blok untuk menampilkan dialog (pop-up) riwayat Barang Keluar beserta kolom pencarian transaksi
@st.dialog("📤 Detail Riwayat Barang Keluar", width="large")
def show_detail_keluar(barang_keluar):
    st.write("Tabel berikut menampilkan data lengkap riwayat penjualan / barang keluar.")
    if barang_keluar:
        search_q = st.text_input("🔍 Cari Transaksi...", key="s_keluar").lower()
        if search_q:
            barang_keluar = [i for i in barang_keluar if search_q in str(i.get('itemName', '')).lower() or search_q in str(i.get('transactionId', '')).lower()]
        cols = {"date": "Tanggal", "itemName": "Barang", "quantity": "Qty", "sellPrice": "Total Omset"}
        from utils_table import render_animated_table
        render_animated_table(barang_keluar, cols)
    else:
        st.info("Belum ada data barang keluar.")

def show():
    st.title("Dashboard")
    
    # Memuat seluruh data utama (inventory, barang masuk, barang keluar) dari database ke memori
    inventory = load('inventory')
        
    barang_masuk = load('barang_masuk')
    barang_keluar = load('barang_keluar')

    total_jenis = len(set(i.get('code') for i in inventory if i.get('code')))
    
    def safe_int(val):
        try: return int(float(val or 0))
        except: return 0
        
    def safe_float(val):
        try: return float(val or 0)
        except: return 0.0

    # Melakukan agregasi/kalkulasi untuk menghitung total-total metrik utama (Stok, Jenis, Nilai Uang)
    total_stok = sum(safe_int(i.get('stock')) for i in inventory)
    total_masuk = sum(safe_int(i.get('quantity')) for i in barang_masuk)
    total_keluar = sum(safe_int(i.get('quantity')) for i in barang_keluar)

    total_nilai_beli = sum(safe_int(i.get('quantity')) * safe_float(i.get('buyPrice')) for i in barang_masuk)
    total_nilai_jual = sum(safe_int(i.get('quantity')) * safe_float(i.get('sellPrice')) for i in barang_keluar)
    total_keuntungan = total_nilai_jual - total_nilai_beli

    # Baris Pertama
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button(f"**Jenis Barang**  \n{total_jenis}", key="btn_jenis", type="primary", use_container_width=True):
            show_detail_master(inventory)
            
    with col2:
        if st.button(f"**Total Stok**  \n{total_stok}", key="btn_stok", type="primary", use_container_width=True):
            show_detail_master(inventory)
            
    with col3:
        if st.button(f"**Barang Masuk**  \n{total_masuk}", key="btn_masuk", type="primary", use_container_width=True):
            show_detail_masuk(barang_masuk)
            
    with col4:
        if st.button(f"**Barang Keluar**  \n{total_keluar}", key="btn_keluar", type="primary", use_container_width=True):
            show_detail_keluar(barang_keluar)

    # Baris Kedua (Hanya untuk Admin/Manajemen)
    role = st.session_state['user']['role'].lower()
    if role in ['admin', 'manajemen']:
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"**Total Nilai Pembelian**  \n{format_rupiah(total_nilai_beli)}", key="btn_nbeli", type="primary", use_container_width=True):
                show_detail_masuk(barang_masuk)
                
        with col2:
            if st.button(f"**Total Omset Penjualan**  \n{format_rupiah(total_nilai_jual)}", key="btn_njual", type="primary", use_container_width=True):
                show_detail_keluar(barang_keluar)
                
        with col3:
            if st.button(f"**Keuntungan Kotor**  \n{format_rupiah(total_keuntungan)}", key="btn_untung", type="primary", use_container_width=True):
                st.info("Keuntungan Kotor adalah selisih Total Omset Penjualan dengan Total Nilai Pembelian.")
        st.write("")
        st.write("")
    else:
        st.write("")
    st.subheader("📈 Grafik Pembelian & Penjualan (Harian)")
    
    # Blok logika untuk memanipulasi data transaksi menggunakan Pandas agar sesuai dengan format grafik (dikelompokkan per tanggal)
    df_in = pd.DataFrame(barang_masuk) if barang_masuk else pd.DataFrame(columns=['date', 'quantity', 'buyPrice'])
    df_out = pd.DataFrame(barang_keluar) if barang_keluar else pd.DataFrame(columns=['date', 'quantity', 'sellPrice'])
    
    in_grouped = pd.DataFrame(columns=['date', 'Pembelian'])
    in_grouped['date'] = pd.to_datetime(in_grouped['date'], errors='coerce')
    in_grouped['Pembelian'] = pd.to_numeric(in_grouped['Pembelian'], errors='coerce')
    
    out_grouped = pd.DataFrame(columns=['date', 'Penjualan'])
    out_grouped['date'] = pd.to_datetime(out_grouped['date'], errors='coerce')
    out_grouped['Penjualan'] = pd.to_numeric(out_grouped['Penjualan'], errors='coerce')
    
    if not df_in.empty and 'date' in df_in.columns:
        df_in['date'] = pd.to_datetime(df_in['date'], errors='coerce')
        df_in['buyPrice'] = pd.to_numeric(df_in['buyPrice'], errors='coerce').fillna(0)
        df_in['quantity'] = pd.to_numeric(df_in['quantity'], errors='coerce').fillna(0)
        df_in['Pembelian'] = df_in['quantity'] * df_in['buyPrice']
        in_grouped = df_in.groupby('date')['Pembelian'].sum().reset_index()
        
    if not df_out.empty and 'date' in df_out.columns:
        df_out['date'] = pd.to_datetime(df_out['date'], errors='coerce')
        df_out['sellPrice'] = pd.to_numeric(df_out['sellPrice'], errors='coerce').fillna(0)
        df_out['quantity'] = pd.to_numeric(df_out['quantity'], errors='coerce').fillna(0)
        df_out['Penjualan'] = df_out['quantity'] * df_out['sellPrice']
        out_grouped = df_out.groupby('date')['Penjualan'].sum().reset_index()
        
    if not in_grouped.empty or not out_grouped.empty:
        df_chart = pd.merge(in_grouped, out_grouped, on='date', how='outer')
        if 'Pembelian' in df_chart.columns:
            df_chart['Pembelian'] = df_chart['Pembelian'].fillna(0)
        if 'Penjualan' in df_chart.columns:
            df_chart['Penjualan'] = df_chart['Penjualan'].fillna(0)
        df_chart = df_chart.sort_values('date')
        df_chart.set_index('date', inplace=True)
        # Use custom highly-animated HTML Bar Chart instead of formal native chart
        from utils_chart import render_animated_barchart
        render_animated_barchart(df_chart)
    else:
        st.info("Belum ada data transaksi untuk ditampilkan pada grafik.")
