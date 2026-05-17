# Cloud Native Energy Dashboard

Aplicație Streamlit pentru analiza datelor energetice, pregătită pentru containere, Kubernetes și CI/CD.

## Rulare locală
```powershell
pip install -r requirements.txt
streamlit run app.py
```

## Containerizare
```powershell
docker build -t energy-dashboard:1.0 .
docker run -p 8501:8501 energy-dashboard:1.0
```

## Kubernetes local prin Rancher Desktop
```powershell
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl get pods
kubectl get svc
```

Accesare aplicație:
http://localhost:30501
