\# Veritabanı ve Makine Öğrenmesi Entegrasyonu: Müşteri Kaybı (Churn) Tahmini



\*\*Ders:\*\* Veritabanı Yönetim Sistemleri

\*\*Öğrenci:\*\* AbdulnaserSheballut(240404928)



Bu proje, PostgreSQL veritabanı ile bir makine öğrenmesi modelini \*\*iki yönlü\*\* entegre eder:



```

PostgreSQL --(SQL sorgusu)--> Python / scikit-learn --(tahminler + metrikler)--> PostgreSQL --> Streamlit arayüzü

```



Veri CSV üzerinden eğitilmez. CSV yalnızca veritabanına ilk aktarım için kullanılır. Model verisini doğrudan SQL ile çeker, tahmin ve performans sonuçlarını tekrar veritabanına yazar.



\## Teknolojiler



\- PostgreSQL 16 (Docker)

\- Python 3.x: pandas, scikit-learn, SQLAlchemy, psycopg2

\- Streamlit (arayüz)

\- Veri seti: \[Telco Customer Churn (Kaggle)](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)



\## Proje yapısı



```

db-ml-project/

├── docker-compose.yml

├── requirements.txt

├── sql/schema.sql          # tablo ve indeks tanımları

├── src/

│   ├── load\_data.py        # CSV -> PostgreSQL (tek seferlik)

│   ├── train\_model.py      # DB'den çek, işle, eğit, test et, DB'ye yaz

│   └── app.py              # Streamlit arayüzü

├── data/                   # telco\_churn.csv buraya konur

└── docs/                   # mimari diyagram, ekran görüntüleri

```



\## Kurulum (adım adım)



\*\*Gereksinimler:\*\* Docker Desktop, Python 3.10+, Git



\### 1. Repoyu klonla



```bash

git clone https://github.com/KULLANICI\_ADIN/db-ml-project.git

cd db-ml-project

```



\### 2. Veri setini indir



Kaggle'dan Telco Customer Churn veri setini indirip CSV dosyasını `data/telco\_churn.csv` adıyla kaydet.



\### 3. PostgreSQL'i başlat



```bash

docker compose up -d

docker exec -it ml\_postgres psql -U admin -d mldb -c "\\dt"

```



`customers`, `predictions` ve `model\_metrics` tabloları listelenmelidir.



\### 4. Python ortamını hazırla



```bash

python -m venv venv

venv\\Scripts\\activate        # Linux/Mac: source venv/bin/activate

pip install -r requirements.txt

```



\### 5. Veriyi veritabanına yükle



```bash

python src/load\_data.py

```



Beklenen çıktı: `Yüklendi: 7043 satır`



\### 6. Modeli eğit (DB'den çeker, sonuçları DB'ye yazar)



```bash

python src/train\_model.py

```



\### 7. Arayüzü çalıştır



```bash

streamlit run src/app.py

```



Tarayıcıda: http://localhost:8501



\## Veritabanı şeması



| Tablo | Açıklama |

|---|---|

| `customers` | Ham müşteri verisi (7043 satır), PK: `customer\_id` |

| `predictions` | Model tahminleri, FK: `customer\_id`, model adı ve olasılık |

| `model\_metrics` | Accuracy, precision, recall, F1 ve eğitim süresi |



İndeksler: `idx\_customers\_contract`, `idx\_predictions\_customer`



\## Sonuçlar



| Model | Accuracy | Precision | Recall | F1 | Eğitim süresi |

|---|---|---|---|---|---|

| Logistic Regression | 0.8003 | 0.6467 | 0.5481 | 0.5933 | 0.036 sn |

| Random Forest | 0.7605 | 0.5569 | 0.4840 | 0.5179 | 1.076 sn |



\### İndeks deneyi (704.300 satırlık test tablosu)



| Sorgu | İndeks | Plan | Süre |

|---|---|---|---|

| `customer\_id = '...'` | Yok | Parallel Seq Scan | 58.958 ms |

| `customer\_id = '...'` | Var | Bitmap Index Scan | 0.666 ms |

| `contract = 'Month-to-month'` (~%55) | Yok | Seq Scan | 96.441 ms |
| `contract = 'Month-to-month'` (~%55) | Var | Seq Scan (indeks kullanılmadı) | 115.099 ms |
| ML eğitim sorgusu (7032 satır) | Yok | Seq Scan | 1.226 ms |



\## Ekran görüntüleri



Ekran görüntüleri `docs/` klasöründedir.



\## Durdurma ve temizleme



```bash

docker compose down        # container'ı durdur (veri kalır)

docker compose down -v     # container + veriyi tamamen sil

```

