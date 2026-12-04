
import sys
import json
import hashlib
import logging
import shutil
import subprocess
from pathlib import Path

from validate import validate_file
from process import process_files

# Project configuration
BASE_DIR = Path.home() / "northstar-retail"
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"
ARCHIVE_DIR = BASE_DIR / "archive"

MANIFEST_FILE = BASE_DIR / "processed_manifest.json"

BUCKET = "northstar-retail-de07-pranjal-2026"
REGION = "ap-south-1"

INCOMING = f"s3://{BUCKET}/incoming/"
QUARANTINE = f"s3://{BUCKET}/quarantine/"
PROCESSED = f"s3://{BUCKET}/processed/"

for folder in [DATA_DIR, OUTPUT_DIR, LOG_DIR, ARCHIVE_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def run_aws_command(command):
    subprocess.run(command, check=True, text=True)


def download_files():
    logging.info("Downloading files from S3")

    run_aws_command([
        "aws", "s3", "cp",
        INCOMING,
        str(DATA_DIR) + "/",
        "--recursive",
        "--region", REGION
    ])


def get_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def load_manifest():
    if not MANIFEST_FILE.exists():
        return {
            "processed_hashes": [],
            "quarantined_hashes": []
        }

    with open(MANIFEST_FILE, "r") as file:
        manifest = json.load(file)

    manifest.setdefault("processed_hashes", [])
    manifest.setdefault("quarantined_hashes", [])

    return manifest


def save_manifest(manifest):
    temporary_file = MANIFEST_FILE.with_suffix(".tmp")

    with open(temporary_file, "w") as file:
        json.dump(manifest, file, indent=4)

    temporary_file.replace(MANIFEST_FILE)


def quarantine_file(file_path, errors):
    file_hash = get_file_hash(file_path)

    destination = QUARANTINE + file_path.name

    logging.warning(
        "Invalid file: %s | Errors: %s",
        file_path.name,
        errors
    )

    run_aws_command([
        "aws", "s3", "cp",
        str(file_path),
        destination,
        "--region", REGION
    ])

    return file_hash


def upload_report(report_path):
    run_aws_command([
        "aws", "s3", "cp",
        str(report_path),
        PROCESSED + "branch_summary.csv",
        "--region", REGION
    ])

    logging.info("Report uploaded successfully")


def main():

    try:
        logging.info("Pipeline started")

        # Load persistent history
        manifest = load_manifest()

        processed_hashes = set(manifest["processed_hashes"])
        quarantined_hashes = set(manifest["quarantined_hashes"])

        # Stage 1: Download
        download_files()

        # Stage 2: Validate and identify new files
        new_hashes = set()
        seen_hashes = set()

        csv_files = sorted(DATA_DIR.glob("*.csv"))

        if not csv_files:
            print("No CSV files found.")
            return

        for file_path in csv_files:

            print("\nChecking:", file_path.name)

            valid, errors = validate_file(file_path)

            if not valid:

                print("STATUS: INVALID")

                for error in errors:
                    print("ERROR:", error)

                file_hash = get_file_hash(file_path)

                if file_hash in quarantined_hashes:
                    print("Already quarantined - skipping upload")
                    continue

                file_hash = quarantine_file(file_path, errors)
                quarantined_hashes.add(file_hash)
                continue

            file_hash = get_file_hash(file_path)

            # Duplicate from an earlier execution
            if file_hash in processed_hashes:
                print("STATUS: DUPLICATE - ALREADY PROCESSED")
                continue

            # Duplicate within the current execution
            if file_hash in seen_hashes:
                print("STATUS: DUPLICATE - SKIPPED")
                continue

            seen_hashes.add(file_hash)
            new_hashes.add(file_hash)

            # Stage 3: Archive new unique valid files
            archive_name = f"{file_hash}_{file_path.name}"
            archive_path = ARCHIVE_DIR / archive_name

            if not archive_path.exists():
                shutil.copy2(file_path, archive_path)

            print("STATUS: VALID - NEW FILE")

        # Preserve report if no new files arrived
        if not new_hashes:
            print("\nNo new valid files to process.")

            manifest["quarantined_hashes"] = sorted(
                quarantined_hashes
            )
            save_manifest(manifest)

            logging.info("No new files found")
            return

        # Stage 4: Rebuild cumulative report from unique archive
        archive_files = sorted(ARCHIVE_DIR.glob("*.csv"))

        report_path = process_files(archive_files)

        # Stage 5: Upload report
        upload_report(report_path)

        # Stage 6: Update manifest only after successful upload
        processed_hashes.update(new_hashes)

        manifest["processed_hashes"] = sorted(processed_hashes)
        manifest["quarantined_hashes"] = sorted(quarantined_hashes)

        save_manifest(manifest)

        logging.info("Pipeline completed successfully")

        print("\nPIPELINE COMPLETED SUCCESSFULLY")

    except subprocess.CalledProcessError as error:
        logging.exception("AWS command failed")
        print("\nAWS command failed:", error)
        sys.exit(1)

    except Exception as error:
        logging.exception("Pipeline failed")
        print("\nPipeline failed:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()

