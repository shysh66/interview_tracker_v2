# Interview Tracker

A full-stack web application for tracking job application activities using natural language input.

## Features

- **User Authentication**: Secure login and registration system
- **Chat-like Interface**: Add activities using natural language (e.g., "I sent CV to CheckPoint for AI engineer position on 30.11.25")
- **Smart NLP Extraction**: Automatically extracts company, position, activity type, date, and contact person
- **Visual Dashboard**: See all your applications and their status at a glance
- **Activity Tracking**: Track various stages of the job application process:
  - Found position
  - Sent CV
  - CV forwarded
  - Screening interview
  - Technical interview
  - Director/VP interview
  - HR interview
  - References check
  - Offer
  - Rejection

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: SQLAlchemy + SQLite
- **Authentication**: JWT tokens
- **NLP**: Pattern-based extraction with optional AI enhancement

### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Charts**: Recharts
- **Icons**: Lucide React
- **Routing**: React Router v6

## Project Structure

```
interview_tracker_v2/
├── backend/                 # Python FastAPI backend
│   ├── app.py              # Main FastAPI application
│   ├── models.py           # Database models
│   ├── schemas.py          # Pydantic schemas
│   ├── auth.py             # Authentication logic
│   ├── database.py         # Database configuration
│   ├── nlp_extractor.py    # NLP extraction service
│   └── requirements.txt    # Python dependencies
├── ui/                     # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   │   ├── Auth/      # Login/Register
│   │   │   ├── Chat/      # Chat interface
│   │   │   ├── Dashboard/ # Dashboard views
│   │   │   └── Layout/    # Layout components
│   │   ├── services/      # API client
│   │   ├── stores/        # Zustand stores
│   │   ├── types/         # TypeScript types
│   │   ├── App.tsx        # Main app component
│   │   └── main.tsx       # Entry point
│   ├── package.json
│   └── vite.config.ts
├── database/               # SQLite database (created on first run)
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file (optional):
   ```bash
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///./database/interview_tracker.db
   ANTHROPIC_API_KEY=your-api-key  # Optional: for AI-enhanced extraction
   ```

5. Run the backend server:
   ```bash
   python app.py
   ```

   The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the UI directory:
   ```bash
   cd ui
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create a `.env` file (optional):
   ```bash
   VITE_API_URL=/api
   ```

4. Run the development server:
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:5173`

## Usage

1. **Register/Login**: Create an account or login with existing credentials

2. **Add Activities**: Use the chat interface to add activities in natural language:
   - "I sent CV to CheckPoint for AI engineer position on 30.11.25"
   - "I had a screening interview with Shira from checkpoint on 15.12"
   - "Ofer forwarded my CV to OmGene on 21.11.25"
   - "Ohad, the CTO from omgene, interviewed me on 7.12.25"

3. **View Dashboard**: See all your applications, statistics, and activity breakdown

4. **Track Progress**: Monitor the status of each application from CV submission to offer/rejection

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user

### Activities
- `POST /activities` - Create activity from natural language
- `GET /activities` - List all activities

### Applications
- `GET /applications` - List all job applications
- `GET /applications/{id}` - Get specific application

### Dashboard
- `GET /dashboard/stats` - Get dashboard statistics
- `GET /dashboard/activity-stats` - Get activity breakdown

## Future Enhancements

- Email notifications for follow-ups
- Calendar integration
- Export data to CSV/PDF
- Advanced analytics and insights
- Mobile app
- Team collaboration features
- Interview preparation resources

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
