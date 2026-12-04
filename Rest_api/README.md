First, you need to create a .env file based on .env.example.
Then, start the Docker containers by running:
```bash
docker compose up -d
```
The server will then be accessible on your host at the following address:`http://localhost:8000/`
The first registered user will automatically be assigned the **admin** role.