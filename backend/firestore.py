import os
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore


def _initialize_firebase():
    if firebase_admin._apps:
        return

    config_path = os.getenv("FIREBASE_CONFIG_PATH", "firebase_config.json")
    project_id = os.getenv("FIRESTORE_PROJECT_ID") or os.getenv("FIREBASE_PROJECT_ID")
    config_file = Path(config_path)
    options = {}
    if project_id:
        options["projectId"] = project_id

    if config_file.exists():
        cred = credentials.Certificate(str(config_file))
        firebase_admin.initialize_app(cred, options=options or None)
        print(f"[firebase] Initialized Firebase Admin using config={config_path} project={project_id or 'default'}")
    else:
        if project_id:
            firebase_admin.initialize_app(options=options)
            print(f"[firebase] Initialized Firebase Admin using ADC project={project_id}")
        else:
            firebase_admin.initialize_app()
            print("[firebase] Initialized Firebase Admin using ADC default project")


_initialize_firebase()
db = firestore.client()
