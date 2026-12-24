
# NAMMA BUS – Smart Bus Tracking System

## Project description

NAMMA BUS is a bus tracking system for passengers, conductors
and administrators. Conductors manually report the current bus
stop and journey status. Passengers can check these updates
without GPS tracking.

## Technology stack

- Frontend: HTML, CSS and JavaScript
- Backend: Python and Flask
- Database: Firebase Realtime Database

## User roles

### Passenger
- Register and log in.
- Search for buses between two stops.
- View route details and the latest conductor update.

### Conductor
- Log in to the assigned bus account.
- Report the current stop and a message.
- Update the journey status.

### Admin
- Manage buses and routes.
- Create conductor accounts and assign buses.
- View dashboard counts and manage user account status.

## Planned features

- Passenger subscriptions and in-app notifications.
- Estimated arrival times.
- Notifications before the passenger's destination stop.

These features are not yet fully connected to the user interface.

## Backend setup

1. Open a terminal in the NAMMA_BUS folder.
2. Change to the backend folder:

   cd backend

3. Install the dependencies:

   pip install -r requirements.txt

4. Create a Firebase project and enable Realtime Database.
5. Create a service account key and save it as
   serviceAccountKey.json inside backend.
6. Create backend/.env with these settings:

   FLASK_SECRET_KEY=replace_with_a_long_random_secret
   FLASK_DEBUG=True
   FIREBASE_DATABASE_URL=replace_with_your_database_url
   FIREBASE_CREDENTIALS=serviceAccountKey.json

7. Start the Flask server:

   python app.py

## Check the backend

Open http://127.0.0.1:5000/api/health in your browser.

The health endpoint reports whether Firebase was initialized.
It does not verify that the database is reachable.

## Security

Never upload .env or serviceAccountKey.json to GitHub.
Use a strong, unique Flask secret key.
Keep debug mode disabled in production.
The current implementation is a learning prototype and needs
additional security checks before public deployment.
