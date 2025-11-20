#!/bin/bash
# تشغيل اختبارات البايثون مع ضبط PYTHONPATH بشكل صحيح
PYTHONPATH=$PWD/backend pytest backend/tests "$@"
