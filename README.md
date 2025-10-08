# gRPC Demo - FastAPI + gRPC + RabbitMQ

Bu proje, Python FastAPI ve gRPC kullanarak mikroservis mimarisini gösteren bir örnektir.

## 🏗️ Mimari

```
HTML Frontend → API 1 (HTTP) → API 2 (gRPC) → RabbitMQ → Logger Service → Log File
```

### Bileşenler

1. **Frontend (HTML)**: Kullanıcı arayüzü - butona tıklayarak log işlemi başlatır
2. **API 1 (FastAPI)**: HTTP endpoint'i olan ve gRPC client olarak çalışan servis
3. **API 2 (gRPC Server)**: gRPC server olarak çalışan ve mesajları kuyruğa yazan servis
4. **RabbitMQ**: Mesaj kuyruğu
5. **Logger Service**: Kuyruktan mesajları okuyup dosyaya yazan servis

## 📋 Gereksinimler

- Python 3.11+
- Docker & Docker Compose (opsiyonel ama önerilen)

## 🚀 Kurulum ve Çalıştırma

### Yöntem 1: Docker ile (Önerilen)

1. **gRPC kod dosyalarını oluştur**:
```powershell
cd grpc-proto
python generate.py
cd ..
```

2. **Docker Compose ile tüm servisleri başlat**:
```powershell
docker-compose up --build
```

Bu komut şu servisleri başlatır:
- RabbitMQ (port 5672, yönetim UI: 15672)
- API 1 (port 8001)
- API 2 (port 50051)
- Logger Service

3. **Frontend'i tarayıcıda aç**:
```powershell
# Frontend klasöründeki index.html dosyasını tarayıcıda açın
start frontend/index.html
```

### Yöntem 2: Manuel Kurulum

#### 1. RabbitMQ'yu başlat:
```powershell
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

#### 2. gRPC kod dosyalarını oluştur:
```powershell
cd grpc-proto
python generate.py
cd ..
```

#### 3. Her servisi ayrı terminal penceresinde çalıştır:

**Terminal 1 - API 2 (gRPC Server)**:
```powershell
cd api2
pip install -r requirements.txt
python main.py
```

**Terminal 2 - API 1 (FastAPI)**:
```powershell
cd api1
pip install -r requirements.txt
python main.py
```

**Terminal 3 - Logger Service**:
```powershell
cd logger-service
pip install -r requirements.txt
python main.py
```

#### 4. Frontend'i tarayıcıda aç:
```powershell
start frontend/index.html
```

## 🧪 Test Etme

1. **Frontend üzerinden**: `frontend/index.html` dosyasını tarayıcıda açın ve "Log Gönder" butonuna tıklayın

2. **cURL ile**:
```powershell
curl -X POST http://localhost:8001/trigger
```

3. **Log dosyasını kontrol edin**:
```powershell
# Docker ile çalıştırıyorsanız:
cat logs/application.log

# Manuel çalıştırıyorsanız:
cat logger-service/application.log
```

## 📊 RabbitMQ Yönetim Paneli

RabbitMQ yönetim paneline erişim:
- URL: http://localhost:15672
- Kullanıcı adı: `guest`
- Şifre: `guest`

Buradan kuyruktaki mesajları izleyebilirsiniz.

## 🔍 API Endpointleri

### API 1 (FastAPI)
- **GET** `/` - Health check
- **POST** `/trigger` - Log işlemini tetikler (gRPC çağrısı yapar)

Swagger UI: http://localhost:8001/docs

### API 2 (gRPC)
- Port: 50051
- Service: `LoggerService`
- Method: `LogMessage(LogRequest) returns (LogResponse)`

## 📁 Proje Yapısı

```
grpc-demo/
├── api1/                      # FastAPI HTTP + gRPC Client
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── api2/                      # gRPC Server + Queue Publisher
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── grpc-proto/                # gRPC Proto Definitions
│   ├── logger.proto
│   ├── generate.py
│   ├── logger_pb2.py         # (oluşturulacak)
│   └── logger_pb2_grpc.py    # (oluşturulacak)
├── logger-service/            # Queue Consumer + File Logger
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                  # HTML Frontend
│   └── index.html
├── logs/                      # Log dosyaları (oluşturulacak)
│   └── application.log
├── docker-compose.yml
└── README.md
```

## 🛠️ Teknolojiler

- **FastAPI**: Modern, hızlı web framework
- **gRPC**: Yüksek performanslı RPC framework
- **Protocol Buffers**: Veri serileştirme
- **RabbitMQ**: Mesaj kuyruğu
- **Pika**: RabbitMQ Python client
- **Docker**: Konteynerizasyon

## 🔄 Çalışma Akışı

1. Kullanıcı HTML sayfasındaki butona tıklar
2. JavaScript, API 1'e HTTP POST isteği gönderir (`/trigger`)
3. API 1, API 2'ye gRPC çağrısı yapar
4. API 2, gelen mesajı RabbitMQ kuyruğuna yazar
5. Logger Service, kuyruktan mesajı okur
6. Logger Service, mesajı dosyaya kaydeder (`application.log`)

## 🐛 Sorun Giderme

### gRPC bağlantı hatası
- API 2'nin çalıştığından emin olun
- Port 50051'in kullanılabilir olduğunu kontrol edin

### RabbitMQ bağlantı hatası
- RabbitMQ'nun çalıştığından emin olun: `docker ps | grep rabbitmq`
- Yeniden başlatın: `docker restart rabbitmq`

### CORS hatası
- API 1'in CORS ayarlarının doğru olduğundan emin olun
- Frontend'i `http://` veya `https://` üzerinden açın

## 📝 Notlar

- Log dosyası `logs/application.log` veya `logger-service/application.log` konumunda oluşturulur
- Her log mesajı timestamp ve metadata ile kaydedilir
- RabbitMQ mesajları persistent olarak saklanır
- Docker Compose ile tüm servisler otomatik olarak birbirine bağlanır

## 🎯 Geliştirme Fikirleri

- [ ] API 1'e authentication ekle
- [ ] Farklı log seviyeleri (DEBUG, INFO, WARNING, ERROR)
- [ ] Log dosyalarını otomatik rotate et
- [ ] Prometheus metrikleri ekle
- [ ] Kubernetes deployment dosyaları hazırla
- [ ] WebSocket ile real-time log streaming

## 📄 Lisans

Bu proje eğitim amaçlıdır ve serbestçe kullanılabilir.
