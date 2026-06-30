import pandas as pd
from io import BytesIO
from fpdf import FPDF
import datetime

def get_current_page_data(selection, utils):
    '''Returns a title and a list of dataframes corresponding to the current page.'''
    title = None
    dfs_dict = {}
    
    if selection == "📊 Dashboard":
        # Load tables
        bm = pd.DataFrame(utils.load('barang_masuk'))
        bk = pd.DataFrame(utils.load('barang_keluar'))
        
        # 1. Tabel Pembelian
        pembelian = []
        tot_qty_beli = 0
        tot_pengeluaran = 0
        for index, row in bm.iterrows():
            qty = row.get('quantity', 0)
            hb = row.get('buyPrice', 0)
            tot_qty_beli += qty
            tot_pengeluaran += row.get('totalPrice', 0)
            
            pembelian.append({
                'Tanggal': row.get('date', ''),
                'Qty': qty,
                'Harga Beli': hb,
                'Supplier': row.get('supplier', '')
            })
            
        # 2. Tabel Penjualan
        penjualan = []
        tot_qty_jual = 0
        tot_pendapatan = 0
        tot_keuntungan = 0
        for index, row in bk.iterrows():
            qty = row.get('quantity', 0)
            hb = row.get('buyPrice', 0)
            hj = row.get('sellPrice', 0)
            profit = (hj - hb) * qty
            
            tot_qty_jual += qty
            tot_pendapatan += row.get('totalPrice', 0)
            tot_keuntungan += profit
            
            penjualan.append({
                'Tanggal': row.get('date', ''),
                'Qty': qty,
                'Harga Beli': hb,
                'Harga Jual': hj,
                'Keuntungan': profit,
                'Customer': row.get('customer', '')
            })
            
        df_beli = pd.DataFrame(pembelian).sort_values('Tanggal') if pembelian else pd.DataFrame(columns=['Tanggal', 'Qty', 'Harga Beli', 'Supplier'])
        df_jual = pd.DataFrame(penjualan).sort_values('Tanggal') if penjualan else pd.DataFrame(columns=['Tanggal', 'Qty', 'Harga Beli', 'Harga Jual', 'Keuntungan', 'Customer'])
        
        # 3. Tabel Total Semuanya
        total_semuanya = [{
            'Total Qty Pembelian': tot_qty_beli,
            'Total Qty Penjualan': tot_qty_jual,
            'Total Pengeluaran': tot_pengeluaran,
            'Total Pendapatan': tot_pendapatan,
            'Total Keuntungan Bersih': tot_keuntungan
        }]
        df_total = pd.DataFrame(total_semuanya)
        
        title = "Laporan Dashboard"
        dfs_dict = {
            "Tabel Pembelian": df_beli,
            "Tabel Penjualan": df_jual,
            "Total Semuanya": df_total
        }
        
    elif selection == "📦 Master Barang":
        title = "Data Master Barang"
        dfs_dict = {"Master Barang": pd.DataFrame(utils.load('inventory'))}
    elif selection == "📂 Kategori Barang":
        title = "Data Kategori Barang"
        dfs_dict = {"Kategori": pd.DataFrame(utils.load('categories'))}
    elif selection == "📥 Barang Masuk":
        title = "Data Barang Masuk"
        dfs_dict = {"Barang Masuk": pd.DataFrame(utils.load('barang_masuk'))}
    elif selection == "📤 Barang Keluar":
        title = "Data Barang Keluar"
        dfs_dict = {"Barang Keluar": pd.DataFrame(utils.load('barang_keluar'))}
    elif selection == "🏢 Supplier":
        title = "Data Supplier"
        dfs_dict = {"Supplier": pd.DataFrame(utils.load('suppliers'))}
    elif selection == "👥 User":
        title = "Data User"
        dfs_dict = {"User": pd.DataFrame(utils.load('users'))}
        
    if not title:
        return None, {}
        
    def format_currency(val):
        try:
            if pd.isna(val) or val == '': return "0"
            return f"{int(float(val)):,}".replace(',', '.')
        except:
            return str(val)
            
    currency_cols = ['Harga Beli', 'Harga Jual', 'Keuntungan', 'Total Pengeluaran', 'Total Pendapatan', 'Total Keuntungan Bersih', 'buyPrice', 'sellPrice']
    
    for k, df in dfs_dict.items():
        if not df.empty:
            for c in df.columns:
                if c in currency_cols:
                    df[c] = df[c].apply(format_currency)
                    
    return title, dfs_dict

def to_excel(dfs_dict):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for sheet_name, df in dfs_dict.items():
            if df.empty:
                df = pd.DataFrame(["Tidak ada data"])
            df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    return output.getvalue()

def to_pdf(title, dfs_dict):
    pdf = FPDF(orientation='L', unit='mm', format='A4')
    
    for sheet_name, df in dfs_dict.items():
        pdf.add_page()
        
        # Company Header
        pdf.set_font("Arial", 'B', 20)
        pdf.cell(0, 10, "HENSHIN LUXURY INVENTORY", 0, 1, 'C')
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(0, 5, "Laporan Resmi Sistem - Dokumen Rahasia", 0, 1, 'C')
        
        # Generate Date
        pdf.set_font("Arial", '', 10)
        pdf.cell(0, 5, f"Tanggal Cetak: {datetime.datetime.now().strftime('%d %b %Y %H:%M:%S')}", 0, 1, 'R')
        
        # Line break
        pdf.line(10, 32, 287, 32)
        pdf.ln(10)
        
        # Title
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, f"{title} - {sheet_name}", 0, 1, 'L')
        pdf.ln(5)
        
        if df.empty:
            pdf.set_font("Arial", '', 12)
            pdf.cell(0, 10, "Tidak ada data untuk ditampilkan.", 0, 1, 'C')
            continue
            
        # Headers
        pdf.set_font("Arial", 'B', 9)
        col_names = df.columns.tolist()
        col_width = 277 / max(1, len(col_names))
        
        for col in col_names:
            pdf.cell(col_width, 10, str(col)[:20], border=1, align='C')
        pdf.ln(10)
        
        # Data
        pdf.set_font("Arial", '', 8)
        for idx, row in df.iterrows():
            for col in col_names:
                val = str(row[col])
                if len(val) > 25: val = val[:22] + "..."
                pdf.cell(col_width, 8, val, border=1)
            pdf.ln(8)
            
        # Signature block
        pdf.ln(20)
        pdf.set_font("Arial", '', 10)
        pdf.cell(100, 5, "Disiapkan Oleh,", 0, 0, 'C')
        pdf.cell(77, 5, "", 0, 0, 'C')
        pdf.cell(100, 5, "Mengetahui (Manajer),", 0, 1, 'C')
        
        pdf.ln(20)
        pdf.cell(100, 5, "(_________________________)", 0, 0, 'C')
        pdf.cell(77, 5, "", 0, 0, 'C')
        pdf.cell(100, 5, "(_________________________)", 0, 1, 'C')
            
    # return bytes
    return pdf.output(dest='S').encode('latin1', errors='replace')

def generate_invoice_pdf(trx_data, trx_type):
    """
    trx_data: dictionary of transaction data
    trx_type: 'Masuk' or 'Keluar'
    """
    pdf = FPDF(orientation='P', unit='mm', format='A5')
    pdf.add_page()
    
    # Store Header
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 8, "HENSHIN LUXURY STORE", 0, 1, 'C')
    pdf.set_font("Arial", '', 9)
    pdf.cell(0, 5, "Jl. Premium No. 1, Jakarta", 0, 1, 'C')
    pdf.cell(0, 5, "Telp: (021) 1234-5678", 0, 1, 'C')
    
    pdf.line(10, 30, 138, 30)
    pdf.ln(8)
    
    # Invoice details
    pdf.set_font("Arial", 'B', 12)
    inv_title = "INVOICE PENJUALAN" if trx_type == 'Keluar' else "INVOICE PEMBELIAN"
    pdf.cell(0, 8, inv_title, 0, 1, 'C')
    pdf.ln(4)
    
    pdf.set_font("Arial", '', 10)
    pdf.cell(40, 6, "ID Transaksi", 0, 0)
    pdf.cell(5, 6, ":", 0, 0)
    pdf.cell(0, 6, str(trx_data.get('transactionId', '-')), 0, 1)
    
    pdf.cell(40, 6, "Tanggal", 0, 0)
    pdf.cell(5, 6, ":", 0, 0)
    pdf.cell(0, 6, str(trx_data.get('date', '-')), 0, 1)
    
    if trx_type == 'Masuk':
        pdf.cell(40, 6, "Supplier", 0, 0)
        pdf.cell(5, 6, ":", 0, 0)
        pdf.cell(0, 6, str(trx_data.get('supplier', '-')), 0, 1)
        
    pdf.line(10, pdf.get_y()+2, 138, pdf.get_y()+2)
    pdf.ln(5)
    
    # Table Header
    pdf.set_font("Arial", 'B', 9)
    pdf.cell(50, 7, "Nama Barang", 1, 0, 'C')
    pdf.cell(15, 7, "Qty", 1, 0, 'C')
    pdf.cell(30, 7, "Harga", 1, 0, 'C')
    pdf.cell(33, 7, "Subtotal", 1, 1, 'C')
    
    # Item row
    pdf.set_font("Arial", '', 9)
    item_name = str(trx_data.get('itemName', '-'))
    if len(item_name) > 22: item_name = item_name[:20] + ".."
    qty = int(trx_data.get('quantity', 0))
    price = float(trx_data.get('sellPrice', 0)) if trx_type == 'Keluar' else float(trx_data.get('buyPrice', 0))
    subtotal = qty * price
    
    pdf.cell(50, 7, item_name, 1, 0, 'L')
    pdf.cell(15, 7, str(qty), 1, 0, 'C')
    pdf.cell(30, 7, f"Rp {int(price):,}".replace(',', '.'), 1, 0, 'R')
    pdf.cell(33, 7, f"Rp {int(subtotal):,}".replace(',', '.'), 1, 1, 'R')
    
    # Totals
    pdf.ln(5)
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(95, 8, "TOTAL KESELURUHAN:", 0, 0, 'R')
    pdf.cell(33, 8, f"Rp {int(subtotal):,}".replace(',', '.'), 0, 1, 'R')
    
    # Footer
    pdf.ln(15)
    pdf.set_font("Arial", 'I', 9)
    pdf.cell(0, 5, "Terima kasih atas transaksi Anda.", 0, 1, 'C')
    pdf.cell(0, 5, "Barang yang sudah dibeli/diterima tidak dapat ditukar/dikembalikan", 0, 1, 'C')
    
    return pdf.output(dest='S').encode('latin1', errors='replace')

