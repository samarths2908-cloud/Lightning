# Lightning Safe Farmer - Product Requirements Document

## Project Overview
**Lightning Safe Farmer** is a mobile application prototype designed to help farmers stay safe from lightning strikes during farming activities. This is a college project demonstration app.

## Target Platform
- **Primary**: Mobile (iOS & Android via Expo Go)
- **Note**: This app requires mobile device features (GPS, TTS) and is designed for mobile-only use

## Core Features

### 1. Lightning Alert / Warning System
**Functionality:**
- GPS location tracking of farmer's field
- Periodic weather condition monitoring (every 5 minutes)
- Mock weather data generation with lightning risk calculation
- Three alert levels:
  - **SAFE** (Green): Normal conditions, safe to work
  - **YELLOW** (Amber): Thunderstorm approaching, stay alert
  - **RED** (Critical): High lightning risk, seek shelter immediately

**Alert Logic:**
- Red Alert: Thunderstorm probability ≥ 70% OR (≥60% with clouds ≥80%)
- Yellow Alert: Thunderstorm probability ≥ 45% OR (clouds ≥70% with precipitation ≥5mm)
- Safe: All other conditions

### 2. Language Support (English & Kannada)
**Implementation:**
- Language toggle button in UI
- Complete translation for all UI text
- Alert messages in both languages:
  - English and ಕನ್ನಡ (Kannada)
- Persistent language preference

### 3. Voice Alerts (Text-to-Speech)
**Functionality:**
- Automatic voice playback when Yellow or Red alerts triggered
- Language-aware TTS (uses selected language)
- Uses expo-speech (built-in, no API costs)

### 4. Auto-Monitoring System
**Features:**
- Toggle for automatic weather checks
- 5-minute interval checking (configurable)
- Last check timestamp display
- Manual "Check Now" option

### 5. Demo/Testing Features
**Purpose:** For college viva demonstration
**Features:**
- "Simulate Yellow Alert" button - triggers mock yellow alert
- "Simulate Red Alert" button - triggers mock red alert
- Allows instant demonstration without waiting for real conditions

## Technical Stack

### Backend (FastAPI + Python)
**File:** `/app/backend/server.py`
**Features:**
- Mock weather data generator
- Lightning risk calculation engine
- Location storage API
- Alert history tracking
- RESTful API endpoints

**API Endpoints:**
- `GET /api/` - Health check
- `POST /api/location/save` - Save farmer location
- `GET /api/location/{farmer_id}` - Get saved location
- `GET /api/weather/check` - Check weather & lightning risk
- `POST /api/alerts/save` - Save alert to history
- `GET /api/alerts/history/{farmer_id}` - Get alert history

### Frontend (React Native + Expo)
**File:** `/app/frontend/app/index.tsx`
**Libraries:**
- `expo-location` - GPS location services
- `expo-speech` - Text-to-speech
- `@react-native-async-storage/async-storage` - Local storage
- `@expo/vector-icons` - UI icons
- `react-native-safe-area-context` - Safe area handling

**Key Components:**
- Location permission handling
- Real-time weather display
- Color-coded alert system
- Weather metrics dashboard
- Language switcher
- Test/demo controls

### Database (MongoDB)
**Collections:**
- `farmer_locations` - Stores GPS coordinates
- `alert_history` - Historical alerts log

## UI/UX Design

### Color Scheme
- **Safe/Primary**: Blue (#3B82F6)
- **Yellow Alert**: Amber (#F59E0B)
- **Red Alert**: Red (#DC2626)
- **Background**: Light Gray (#F9FAFB)
- **Cards**: White with subtle shadows

### Screens/Sections
1. **Header**: App title + Language toggle
2. **Location Card**: Current GPS coordinates/address
3. **Alert Display**: Large color-coded alert with icon
4. **Weather Info**: Grid showing temperature, humidity, wind, thunderstorm probability
5. **Controls**: Auto-check toggle, last check time
6. **Action Buttons**: Check Now, Test Alerts

### Mobile-First Design
- Touch-friendly buttons (minimum 44pt)
- ScrollView for content
- SafeAreaView for notch/status bar handling
- Responsive layout
- Icon-driven interface

## Permissions Required

### iOS (app.json)
- `NSLocationWhenInUseUsageDescription`: "Track farm location for lightning alerts"
- `NSSpeechRecognitionUsageDescription`: "Voice alerts for lightning warnings"

### Android (app.json)
- `ACCESS_FINE_LOCATION`
- `ACCESS_COARSE_LOCATION`

## Data Flow

### Initial Setup
1. User opens app
2. App requests location permission
3. User enables GPS → location saved to backend
4. First weather check performed

### Continuous Monitoring
1. Auto-check enabled (default)
2. Every 5 minutes: fetch location → check weather → calculate risk
3. If Yellow/Red: Display alert + play voice message
4. Save alert to history

### Demo Mode
1. User taps "Simulate Yellow/Red Alert"
2. Backend generates mock high-risk weather
3. Alert displayed immediately
4. Voice alert plays

## Future Enhancements (Out of Scope for MVP)
- Historical weather graphs
- Multiple farm location support
- Weather forecast (3-day)
- Community alert sharing
- Offline mode improvements
- Push notifications

## Testing Strategy
- Manual testing on physical devices via Expo Go
- GPS functionality verification
- Voice alert testing in both languages
- Demo button testing for viva
- Network error handling

## College Viva Preparation
**Key Demonstration Points:**
1. Show language toggle (English ↔ Kannada)
2. Demonstrate GPS location capture
3. Use test buttons to show Red alert with voice
4. Explain mock weather logic
5. Show auto-check feature
6. Display weather metrics dashboard

**Technical Explanation Points:**
- Mobile-first architecture
- REST API design
- MongoDB data storage
- React Native component structure
- Expo ecosystem benefits
- Safety-focused UX design

## Project Status
✅ **Completed Features:**
- Backend API with mock weather generation
- Frontend mobile UI
- GPS location tracking
- Bilingual support (EN/KN)
- Voice alerts (TTS)
- Auto-monitoring system
- Demo/test buttons
- Weather metrics display
- Alert history tracking

## Installation & Running

### Backend
```bash
cd /app/backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend
```bash
cd /app/frontend
yarn install
expo start --tunnel
# Scan QR code with Expo Go app
```

## Notes
- **No paid APIs used** - fully functional with mock data
- **Offline-capable** - works without internet (uses local storage)
- **Demo-ready** - test buttons for instant demonstration
- **Educational purpose** - designed for college project viva
