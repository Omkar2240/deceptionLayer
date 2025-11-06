# DeceptionLayer Development Guide

## 🔧 Development Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git
- VS Code (recommended)

### Initial Setup

1. **Clone and navigate to the project**
```bash
git clone <repository-url>
cd deceptionlayer
```

2. **Backend Development Setup**
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest black isort flake8
```

3. **Frontend Development Setup**
```bash
cd frontend

# Install dependencies
npm install

# Install development dependencies
npm install --save-dev @types/node @typescript-eslint/eslint-plugin
```

## 🏃‍♂️ Running in Development Mode

### Option 1: Manual Start (Recommended for Development)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
export FLASK_ENV=development  # Windows: set FLASK_ENV=development
python app.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### Option 2: Quick Start Script

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest tests/ -v
python -m pytest tests/ --cov=. --cov-report=html
```

### Frontend Testing
```bash
cd frontend
npm test
npm run test:coverage
```

## 🎨 Code Formatting

### Python (Backend)
```bash
cd backend
black .
isort .
flake8 .
```

### TypeScript/JavaScript (Frontend)
```bash
cd frontend
npm run format
npm run lint
npm run lint:fix
```

## 📁 Project Structure Explained

```
deceptionlayer/
├── backend/                    # Python Flask API
│   ├── app.py                 # Main Flask application
│   ├── model.py               # AI model implementation
│   ├── train.py               # Training script
│   ├── requirements.txt       # Python dependencies
│   ├── tests/                 # Backend tests
│   └── models/                # Trained model storage
├── frontend/                   # Next.js React application
│   ├── src/
│   │   ├── app/               # Next.js 14 app directory
│   │   │   ├── page.tsx       # Main page component
│   │   │   ├── layout.tsx     # App layout
│   │   │   └── globals.css    # Global styles
│   │   └── components/        # Reusable React components
│   │       ├── DeceptionAnalyzer.tsx  # Main analysis component
│   │       ├── Header.tsx     # Navigation header
│   │       └── Footer.tsx     # Footer component
│   ├── public/                # Static assets
│   ├── package.json           # Node.js dependencies
│   └── next.config.js         # Next.js configuration
├── data/                      # Training and test data
│   ├── train.jsonl           # Training dataset
│   ├── validation.jsonl      # Validation dataset
│   └── test.jsonl            # Test dataset
├── .env.example              # Environment configuration template
├── start.sh                  # Linux/Mac startup script
├── start.bat                 # Windows startup script
└── README.md                 # Project documentation
```

## 🔄 Development Workflow

### Adding New Features

1. **Create a feature branch**
```bash
git checkout -b feature/your-feature-name
```

2. **Backend Development**
   - Add new endpoints in `app.py`
   - Implement model changes in `model.py`
   - Add training logic in `train.py`
   - Write tests in `tests/`

3. **Frontend Development**
   - Create new components in `src/components/`
   - Update main page in `src/app/page.tsx`
   - Add styles using Tailwind CSS
   - Implement API calls for new endpoints

4. **Testing**
   - Write unit tests for new functionality
   - Test API endpoints manually
   - Test UI components in browser

5. **Documentation**
   - Update README.md if needed
   - Add API documentation for new endpoints
   - Comment complex code sections

### Code Quality Standards

#### Python (Backend)
- Follow PEP 8 style guidelines
- Use type hints where possible
- Write docstrings for functions and classes
- Maintain test coverage above 80%

#### TypeScript/React (Frontend)
- Use TypeScript for type safety
- Follow React best practices
- Use functional components with hooks
- Maintain component documentation

### Environment Variables

Create a `.env` file in the root directory:
```env
# Backend
FLASK_ENV=development
SECRET_KEY=your-development-secret-key
DEBUG=True

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:5000/api

# Model
MODEL_PATH=models/deception_model.pth
BERT_MODEL_NAME=bert-base-uncased
```

## 🚀 Building for Production

### Backend Production Build
```bash
cd backend
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 app:app
```

### Frontend Production Build
```bash
cd frontend
npm run build
npm start
```

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up --build
```

## 📊 Monitoring and Logging

### Backend Logging
Logs are configured in `app.py` and output to:
- Console (development)
- File: `deceptionlayer.log` (production)

### Performance Monitoring
- API response times
- Model inference latency
- Memory usage
- Error rates

## 🐛 Debugging

### Backend Debugging
1. Set breakpoints in VS Code
2. Use Flask debug mode: `export FLASK_ENV=development`
3. Check logs: `tail -f deceptionlayer.log`

### Frontend Debugging
1. Use browser developer tools
2. Check Network tab for API calls
3. Use React Developer Tools extension

### Common Issues

**Backend won't start:**
- Check Python version: `python --version`
- Verify virtual environment is activated
- Install missing dependencies: `pip install -r requirements.txt`

**Frontend won't start:**
- Check Node.js version: `node --version`
- Clear npm cache: `npm cache clean --force`
- Delete node_modules and reinstall: `rm -rf node_modules && npm install`

**API connection issues:**
- Verify backend is running on correct port
- Check CORS configuration
- Verify API URLs in frontend

## 📚 Useful Commands

### Development
```bash
# Start development servers
npm run dev:both          # Start both frontend and backend
npm run dev:frontend      # Frontend only
npm run dev:backend       # Backend only

# Testing
npm run test:all          # Run all tests
npm run test:backend      # Backend tests only
npm run test:frontend     # Frontend tests only

# Code quality
npm run format:all        # Format all code
npm run lint:all          # Lint all code
```

### Model Training
```bash
# Train with default settings
python train.py

# Train with custom parameters
python train.py --epochs 15 --batch-size 32 --learning-rate 1e-5

# Evaluate trained model
python evaluate.py --model-path models/deception_model.pth
```

## 🤝 Contributing Guidelines

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Write/update tests**
5. **Ensure code quality checks pass**
6. **Update documentation**
7. **Submit a pull request**

### Pull Request Template
- [ ] Code follows style guidelines
- [ ] Tests pass
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)
- [ ] Performance impact considered

---

Happy coding! 🎉
