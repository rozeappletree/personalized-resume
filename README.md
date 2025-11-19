

```
docker build -t resume-app -f Dockerfile .
```

```
docker run -p 8501:8501 -e GEMINI_API_KEY="" resume-app
```