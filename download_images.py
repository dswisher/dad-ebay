#!/usr/bin/env python3
"""
Download eBay product images from CSV file.

This script reads the ebay_combined.csv file and downloads all images
from the "Image URL" column, saving them to the IMAGES directory.
"""

import csv
import os
import sys
import time
import argparse
from urllib.parse import urlparse
from urllib.request import urlretrieve
from pathlib import Path


def extract_unique_id(url):
    """
    Extract unique identifier from eBay image URL.

    Handles two patterns:
    1. https://i.ebayimg.com/images/g/XccAAOSwyQtV36Ec/s-l500.jpg
       -> Returns: XccAAOSwyQtV36Ec
    2. https://thumbs3.ebaystatic.com/pict/112427302286_1.jpg
       -> Returns: 112427302286_1

    Returns:
        Tuple of (unique_id, extension, pattern_type) or (None, None, None) if pattern not recognized
    """
    parsed = urlparse(url)
    path_parts = parsed.path.split('/')

    # Pattern 1: i.ebayimg.com
    if 'i.ebayimg.com' in parsed.netloc and '/images/g/' in parsed.path:
        unique_id = path_parts[-2]  # Second to last part
        filename = path_parts[-1]
        ext = os.path.splitext(filename)[1]
        return unique_id, ext, 'i.ebayimg.com'

    # Pattern 2: ebaystatic.com
    elif 'ebaystatic.com' in parsed.netloc and '/pict/' in parsed.path:
        filename = path_parts[-1]
        unique_id = os.path.splitext(filename)[0]
        ext = os.path.splitext(filename)[1]
        return unique_id, ext, 'ebaystatic.com'

    return None, None, None


def download_images(csv_file, output_dir, test_mode=False):
    """
    Download all images from the CSV file.

    Args:
        csv_file: Path to the CSV file containing image URLs
        output_dir: Directory where images will be saved
        test_mode: If True, download only 1 image from each URL pattern
    """
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    downloaded = 0
    skipped = 0
    errors = []
    patterns_downloaded = set()  # Track which patterns we've downloaded in test mode

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for idx, row in enumerate(reader, start=1):
            url = row.get('Image URL', '').strip()

            if not url:
                continue

            # Extract unique ID, extension, and pattern type
            unique_id, ext, pattern_type = extract_unique_id(url)

            if not unique_id:
                errors.append(f"Row {idx}: Unrecognized URL pattern: {url}")
                continue

            # In test mode, skip if we already downloaded from this pattern
            if test_mode and pattern_type in patterns_downloaded:
                continue

            # Build output filename
            output_file = os.path.join(output_dir, f"{unique_id}{ext}")

            # Skip if already downloaded
            if os.path.exists(output_file):
                print(f"[SKIP] {unique_id}{ext} already exists")
                skipped += 1
                # In test mode, still mark this pattern as "downloaded"
                if test_mode:
                    patterns_downloaded.add(pattern_type)
                continue

            # Download the image
            try:
                print(f"[DOWNLOAD] {unique_id}{ext} from {url} (pattern: {pattern_type})")
                urlretrieve(url, output_file)
                downloaded += 1
                patterns_downloaded.add(pattern_type)

                # Rate limiting: sleep for 1 second after each download
                time.sleep(1)

                # In test mode, stop after downloading 1 from each pattern
                if test_mode and len(patterns_downloaded) >= 2:
                    print("\n[TEST MODE] Downloaded 1 image from each pattern, stopping.")
                    break

            except Exception as e:
                error_msg = f"Row {idx}: Failed to download {url}: {e}"
                errors.append(error_msg)
                print(f"[ERROR] {error_msg}")

    # Print summary
    print("\n" + "="*60)
    print("DOWNLOAD SUMMARY")
    print("="*60)
    print(f"Downloaded: {downloaded}")
    print(f"Skipped (already exists): {skipped}")
    print(f"Errors: {len(errors)}")

    if errors:
        print("\nErrors encountered:")
        for error in errors:
            print(f"  - {error}")


def main():
    parser = argparse.ArgumentParser(
        description='Download eBay product images from CSV file.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Test mode (download 1 image from each pattern):
    python3 download_images.py --test

  Full download:
    python3 download_images.py
        """
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test mode: download only 1 image from each URL pattern'
    )
    parser.add_argument(
        '--csv',
        default='ebay_combined.csv',
        help='CSV file to read (default: ebay_combined.csv)'
    )
    parser.add_argument(
        '--output',
        default='IMAGES',
        help='Output directory for images (default: IMAGES)'
    )

    args = parser.parse_args()

    if not os.path.exists(args.csv):
        print(f"Error: {args.csv} not found!")
        sys.exit(1)

    mode = "TEST MODE" if args.test else "FULL DOWNLOAD"
    print(f"Mode: {mode}")
    print(f"Reading from: {args.csv}")
    print(f"Saving images to: {args.output}/")
    if not args.test:
        print("Rate limit: 1 image per second")
    print("="*60)

    download_images(args.csv, args.output, test_mode=args.test)


if __name__ == '__main__':
    main()
