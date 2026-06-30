import streamlit as st
import pandas as pd
import datetime
from utils import load, save, next_id, update_stock, log_activity

def show():
    st.title("Barang Keluar (Penjualan)")
    
    # Memuat data riwayat barang keluar dan data inventaris dari database
    items = load('barang_keluar')
    inventory = load('inventory')
    
    search_query = st.text_input("🔍 Cari Data Barang Keluar (Ketik ID, Kode, atau Nama Barang...)", key="search_bk_top").lower()
    st.markdown("<br>", unsafe_allow_html=True)

    # Blok form input untuk mencatat transaksi penjualan (barang keluar) baru
    with st.expander("Catat Barang Keluar"):
        with st.form("form_bk"):
            inv_options = {f"{i['code']} - {i['name']} (Stok: {i.get('stock',0)})": i for i in inventory}
            b_choice = st.selectbox("Pilih Barang (Ketik/Scan Barcode disini)", options=[""] + list(inv_options.keys()))
            qty = st.number_input("Jumlah (Qty)", min_value=1, step=1)
            date = st.date_input("Tanggal", datetime.date.today())
            
            submit = st.form_submit_button("Simpan Transaksi")
            if submit:
                # Validasi: pastikan user sudah memilih barang
                if not b_choice:
                    st.error("Pilih barang terlebih dahulu!")
                else:
                    item_inv = inv_options[b_choice]
                    
                    if int(item_inv.get('stock', 0)) < qty:
                        st.error(f"Stok tidak mencukupi. Stok saat ini: {item_inv.get('stock', 0)}")
                    else:
                        b_code = item_inv['code']
                        b_name = item_inv['name']
                        b_buy = float(item_inv.get('buyPrice', 0))
                        b_sell = float(item_inv.get('sellPrice', 0))

                        # Membuat ID transaksi unik secara otomatis dengan format TRXxxx
                        n = len(items) + 1
                        t_ids = [i['transactionId'] for i in items]
                        t_id = f"TRX{n:03d}"
                        while t_id in t_ids:
                            n += 1
                            t_id = f"TRX{n:03d}"
                            
                        new_item = {
                            'id': next_id(items),
                            'transactionId': t_id,
                            'itemCode': b_code,
                            'itemName': b_name,
                            'quantity': qty,
                            'date': str(date),
                            'buyPrice': b_buy,
                            'sellPrice': b_sell
                        }
                        # Menyimpan transaksi, mengurangi stok, dan mencatat ke log audit
                        items.append(new_item)
                        save('barang_keluar', items)
                        
                        # Update stok (kurangi)
                        update_stock(b_code, qty, 'out')
                        log_activity(st.session_state['user']['username'], 'Transaksi Keluar', f"Menjual {qty} {b_name}")
                        
                        st.success("Transaksi berhasil dicatat!")
                        st.rerun()

    # Mengecek apakah ada riwayat data, lalu menerapkan filter pencarian
    if items:
        filtered_items = items
        if search_query:
            filtered_items = [i for i in items if search_query in str(i.get('transactionId', '')).lower() or search_query in str(i.get('itemCode', '')).lower() or search_query in str(i.get('itemName', '')).lower()]
            
        if not filtered_items:
            st.info("Pencarian tidak menemukan hasil.")
        else:
            cols = {
                "transactionId": "ID Transaksi",
                "itemCode": "Kode",
                "itemName": "Barang",
                "quantity": "Qty",
                "date": "Tanggal",
                "buyPrice": "Harga Beli",
                "sellPrice": "Harga Jual"
            }
            from utils_table import render_animated_table
            render_animated_table(filtered_items, cols)
        
        role = st.session_state['user']['role'].lower()
        st.markdown("### Aksi Transaksi")
        colA, colB = st.columns(2)
        
        # Blok cetak invoice: user memilih transaksi lalu bisa mengunduh invoice dalam format PDF
        with colA:
            st.markdown("#### 🖨️ Cetak Invoice")
            print_opts = {f"{i['transactionId']} - {i['itemName']} ({i['quantity']} qty)": i for i in items}
            to_print_label = st.selectbox("Pilih Transaksi untuk Dicetak", options=[""] + list(print_opts.keys()), key="print_out")
            if to_print_label:
                trx_data = print_opts[to_print_label]
                from utils_export import generate_invoice_pdf
                pdf_bytes = generate_invoice_pdf(trx_data, 'Keluar')
                st.download_button(
                    label="📥 Unduh Invoice (PDF)",
                    data=pdf_bytes,
                    file_name=f"Invoice_Penjualan_{trx_data['transactionId']}.pdf",
                    mime="application/pdf",
                    type="primary"
                )
                
        # Blok pembatalan transaksi (hanya admin/manajemen): mengembalikan stok dan menghapus data transaksi
        if role in ['admin', 'manajemen']:
            with colB:
                st.markdown("#### ❌ Batalkan Transaksi")
                del_opts = {f"{i['transactionId']} - {i['itemName']} ({i['quantity']} qty)": i['transactionId'] for i in items}
                to_delete_label = st.selectbox("Batalkan Transaksi", options=[""] + list(del_opts.keys()), key="del_out")
                if st.button("Batalkan"):
                    if to_delete_label:
                        to_delete = del_opts[to_delete_label]
                        item = next((i for i in items if i['transactionId'] == to_delete), None)
                        if item:
                            # Kembalikan stok
                            update_stock(item['itemCode'], -int(item['quantity']), 'out')
                            items = [i for i in items if i['transactionId'] != to_delete]
                            save('barang_keluar', items)
                            log_activity(st.session_state['user']['username'], 'Batal Transaksi Keluar', f"Membatalkan penjualan {to_delete}")
                            st.success("Transaksi dibatalkan!")
                            st.rerun()
