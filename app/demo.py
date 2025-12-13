"""CLI demo for attendance and billing flows using Onesender."""
from __future__ import annotations

import argparse
from datetime import datetime

from app.attendance_service import record_attendance
from app.billing_service import create_invoice
from app.menu import run_menu


class DateTimeAction(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        try:
            setattr(namespace, self.dest, datetime.fromisoformat(values))
        except ValueError as exc:
            raise argparse.ArgumentTypeError("Use ISO format, e.g. 2024-05-18T14:00") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bimbelku Onesender demo")
    subparsers = parser.add_subparsers(dest="command", required=True)

    attend = subparsers.add_parser("attendance", help="Record attendance and send WhatsApp")
    attend.add_argument("student_id")
    attend.add_argument("student_name")
    attend.add_argument("guardian_phone")
    attend.add_argument("branch")
    attend.add_argument("class_name")
    attend.add_argument("status")
    attend.add_argument("session_time", action=DateTimeAction)

    invoice = subparsers.add_parser("invoice", help="Create invoice and send WhatsApp")
    invoice.add_argument("invoice_number")
    invoice.add_argument("student_id")
    invoice.add_argument("student_name")
    invoice.add_argument("guardian_phone")
    invoice.add_argument("branch")
    invoice.add_argument("amount", type=float)
    invoice.add_argument("due_date", action=DateTimeAction)
    invoice.add_argument("payment_link", nargs="?")

    subparsers.add_parser("menu", help="Tampilkan menu utama seperti aplikasi mobile")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "attendance":
        result = record_attendance(
            student_id=args.student_id,
            student_name=args.student_name,
            guardian_phone=args.guardian_phone,
            branch=args.branch,
            class_name=args.class_name,
            status=args.status,
            session_time=args.session_time,
        )
    elif args.command == "invoice":
        result = create_invoice(
            invoice_number=args.invoice_number,
            student_id=args.student_id,
            student_name=args.student_name,
            guardian_phone=args.guardian_phone,
            branch=args.branch,
            amount=args.amount,
            due_date=args.due_date,
            payment_link=args.payment_link,
        )
    else:
        run_menu()
        return

    print(result)


if __name__ == "__main__":
    main()
