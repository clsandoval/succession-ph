# Succession Project

## Directory Structure

```
succession/
├── succession-backend/          # Python Flask backend
├── succession-frontend/         # Next.js frontend
└── checkout-session-samples/    # Example code for payment integration with Magpie
```

## Backend Server (Python Flask)

**Setup:**
```bash
cd succession-backend
pip install -r requirements.txt
```

**Run:**
```bash
cd succession-backend
python main.py
```
- Runs on port 5000 by default
- Use PORT environment variable to change port

**Tests:**
```bash
cd succession-backend
python -m pytest
```

## Frontend Server (Next.js)

**Setup:**
```bash
cd succession-frontend
npm install
```

**Development:**
```bash
cd succession-frontend
npm run dev
```

**Production:**
```bash
cd succession-frontend
npm run build
npm run start
```

**Linting:**
```bash
cd succession-frontend
npm run lint
```

## Testing

**Backend Tests:**
- Framework: pytest
- Command: `cd succession-backend && python -m pytest`
- Test files located in: `succession-backend/tests/`

**Frontend Tests:**
- No specific test command found in package.json
- Standard Next.js project structure