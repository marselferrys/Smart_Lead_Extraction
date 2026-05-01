import streamlit as st
import pandas as pd
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# Integrasikan script scraping Anda di sini (contoh menggunakan data dummy untuk demo yang stabil)
def scrape_google_maps(keyword, lokasi, target_jumlah):
    # 1. Setup Chrome Options
    chrome_options = Options()
    # chrome_options.add_argument("--headless") # Aktifkan jika tidak ingin melihat browser terbuka
    chrome_options.add_argument("--lang=id")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    
    # 2. Akses Google Maps
    search_query = f"{keyword} di {lokasi}"
    driver.get(f"https://www.google.com/maps/search/{search_query}")
    
    leads_data = []
    
    try:
        # Menunggu elemen hasil pencarian muncul
        wait = WebDriverWait(driver, 10)
        
        # 3. Proses Infinite Scroll
        # Menemukan kontainer hasil pencarian di panel kiri
        scrollable_div = wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@aria-label, 'Hasil untuk')]")))
        
        while len(leads_data) < target_jumlah:
            # Scroll ke bawah
            driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
            time.sleep(2) # Memberi waktu loading data baru
            
            # 4. Ambil Elemen Toko
            items = driver.find_elements(By.CLASS_NAME, "hfpxzc")
            
            for item in items:
                if len(leads_data) >= target_jumlah:
                    break
                    
                nama = item.get_attribute("aria-label")
                link = item.get_attribute("href")
                
                # Menghindari duplikasi
                if not any(d['Nama Toko'] == nama for d in leads_data):
                    leads_data.append({
                        "Nama Toko": nama,
                        "Link Gmaps": link
                    })
            
            # Cek apakah sudah mentok bawah (muncul pesan 'Anda telah sampai di akhir daftar')
            if "Anda telah sampai di akhir daftar" in driver.page_source:
                break

        # 5. Ekstraksi Detail (Opsional - Jika butuh No. Telp & Alamat spesifik)
        # Catatan: Bagian ini memakan waktu lebih lama karena harus klik satu per satu
        for lead in leads_data:
            driver.get(lead['Link Gmaps'])
            time.sleep(2)
            try:
                lead['Alamat'] = driver.find_element(By.XPATH, "//button[contains(@data-item-id, 'address')]").text
            except:
                lead['Alamat'] = "Tidak ditemukan"
            
            try:
                lead['No. Telepon'] = driver.find_element(By.XPATH, "//button[contains(@data-item-id, 'phone')]").text
            except:
                lead['No. Telepon'] = "Tidak ditemukan"

    finally:
        driver.quit()
    
    return pd.DataFrame(leads_data)
  
st.set_page_config(page_title="Lead Extractor - CV Anugrah Bangunan", layout="wide")

# Header Aplikasi
st.title("🚀 Smart Lead Extractor")
st.markdown("Alat otomatisasi untuk mencari calon toko bangunan baru melalui Google Maps.")

# Sidebar untuk Pengaturan
st.sidebar.header("Konfigurasi Pencarian")
lokasi = st.sidebar.text_input("Target Wilayah (Contoh: Lampung Selatan)", "Bandar Lampung")
keyword = st.sidebar.text_input("Kata Kunci", "Toko Bangunan")
jumlah_data = st.sidebar.slider("Jumlah Data yang Dicari", 10, 100, 20)

if st.sidebar.button("Mulai Ekstraksi"):
    with st.spinner('Sedang mencari data di Google Maps...'):
        # Simulasi proses scraping (Di sini Anda bisa memanggil fungsi Selenium Anda)
        hasil = scrape_google_maps(keyword, lokasi, jumlah_data)
        time.sleep(3) 
      
        df = pd.DataFrame(hasil)
        
        st.success(f"Berhasil menemukan {len(df)} calon pelanggan di {lokasi}!")
        
        # Menampilkan Data
        st.dataframe(df, use_container_width=True)
        
        # Fitur Download CSV
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Data (CSV)",
            data=csv,
            file_name=f'leads_{lokasi}.csv',
            mime='text/csv',
        )

else:
    st.info("Masukkan lokasi di sidebar dan klik 'Mulai Ekstraksi' untuk mencari data.")

# Footer Teknis
st.markdown("---")
st.caption("Developed by Marchel Ferry - IT Executive Candidate")
