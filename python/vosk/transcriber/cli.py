#!/usr/bin/env python3

import argparse
import logging
import sys
import os

import requests
from pathlib import Path
from vosk import list_models, list_languages, MODEL_LIST_URL
from vosk.transcriber.transcriber import Transcriber

parser = argparse.ArgumentParser(
        description = "Transcribe audio file and save result in selected format")
parser.add_argument(
        "--model", "-m", type=str,
        help="model path")
parser.add_argument(
        "--server", "-s", type=str,
        help="use server for recognition. For example ws://localhost:2700")
parser.add_argument(
        "--list-models", default=False, action="store_true",
        help="list available models")
parser.add_argument(
        "--list-languages", default=False, action="store_true",
        help="list available languages")
parser.add_argument(
        "--model-name", "-n", type=str,
        help="select model by name")
parser.add_argument(
        "--lang", "-l", default="en-us", type=str,
        help="select model by language")
parser.add_argument(
        "--input", "-i", type=str,
        help="audiofile")
parser.add_argument(
        "--output", "-o", default="", type=str,
        help="optional output filename path")
parser.add_argument(
        "--output-type", "-t", default="txt", type=str, choices=["txt", "srt", "json"],
        help="optional arg output data type")
parser.add_argument(
        "--tasks", "-ts", type=int,
        help="number of parallel recognition tasks (default: CPU count locally, 10 on server)")
parser.add_argument(
        "--log-level", default="INFO",
        help="logging level")

def main():

    args = parser.parse_args()
    if args.tasks is not None and args.tasks < 1:
        parser.error("--tasks must be a positive integer")
    log_level = args.log_level.upper()
    logging.getLogger().setLevel(log_level)

    if args.list_models is True:
        list_models()
        return

    if args.list_languages is True:
        list_languages()
        return

    if args.server is None and args.model is None and args.model_name is None:
        try:
            response = requests.get(MODEL_LIST_URL, timeout=10)
            languages = {model["lang"] for model in response.json()}
        except requests.RequestException:
            languages = None
        if languages is not None and args.lang not in languages:
            logging.info("Invalid language '%s' requested. "
                "Run 'vosk-transcriber --list-languages' to see the list of "
                "supported languages" % args.lang)
            sys.exit(1)

    if not args.input:
        logging.info("Please specify input file or directory")
        sys.exit(1)

    if not Path(args.input).exists():
        logging.info(f"File/folder {args.input} does not exist, "\
            "please specify an existing file/directory")
        sys.exit(1)

    if Path(args.input).is_dir() and args.output:
        try:
            Path(args.output).mkdir(parents=True, exist_ok=True)
        except OSError as error:
            parser.error(f"Cannot create --output directory: {error}")

    transcriber = Transcriber(args)

    if Path(args.input).is_dir():
        task_list = [(Path(args.input, fn),
            Path(args.output,
            Path(fn).stem).with_suffix("." + args.output_type)) for fn in os.listdir(args.input)
            if Path(args.input, fn).is_file()]
    elif Path(args.input).is_file():
        if args.output == "":
            task_list = [(Path(args.input), args.output)]
        else:
            task_list = [(Path(args.input), Path(args.output))]
    else:
        logging.info("Wrong arguments")
        sys.exit(1)

    transcriber.process_task_list(task_list)

if __name__ == "__main__":
    main()
