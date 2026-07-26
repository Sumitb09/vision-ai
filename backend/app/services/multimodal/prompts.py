"""Reusable, JSON-oriented vision-language prompts."""

IMAGE_DESCRIPTION = "Analyze this image. Return JSON with caption, objects, scene, people, activities, summary, reasoning, and confidence from 0 to 1. Do not use markdown."
SCREENSHOT_EXPLANATION = "Explain this screenshot in detail. Identify visible application, UI state, errors, terminal output, and the most useful next action. Return JSON with screen_description, applications, issues, suggested_actions, summary, confidence."
DOCUMENT_SUMMARY = "Analyze this document image. Return JSON with summary, entities, key_points, questions, action_items, and confidence. Preserve important numbers."
INVOICE_EXTRACTION = "Extract this invoice as JSON: vendor, invoice_number, date, due_date, currency, subtotal, tax, total, line_items, confidence."
RECEIPT_EXTRACTION = "Extract this receipt as JSON: merchant, date, currency, total, items, payment_method, confidence."
CHART_EXPLANATION = "Analyze this chart. Return JSON with chart_type, title, series, trend, outliers, summary, confidence. State uncertainty where labels are unreadable."
UI_DESCRIPTION = "Analyze this software UI. Return JSON with screen_description, buttons, forms, menus, dialogs, icons, suggested_actions, confidence."
