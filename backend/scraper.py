"""TPT Analyzer — ScrapingBee Scraper"""
import os
import re
import json
import random
import asyncio
import requests
from datetime import datetime
from typing import List, Dict, Any
from bs4 import BeautifulSoup

from calculator import enrich_product

SCRAPINGBEE_KEY = os.getenv("SCRAPINGBEE_API_KEY", "")
SCRAPINGBEE_URL = "https://app.scrapingbee.com/api/v1/"

# TPT uses Algolia for search — these are TPT's client-side (read-only) credentials.
# Set TPT_ALGOLIA_KEY env var on Railway to override when this key expires.
ALGOLIA_APP_ID = os.getenv("TPT_ALGOLIA_APP_ID", "FNSE9IYL6S")
ALGOLIA_API_KEY = os.getenv(
    "TPT_ALGOLIA_KEY",
    "YWQzNjM4ZTk0OGZlMzVlMTVlZWVkMzFiZDkwNGE5OTQ4NDI1ODQ5ZWQzZWZiMzQ5ZGUxNjQ3YTQwMWYzYjg1M2ZpbHRlcnM9JTI4aXNGcmVlJTNBZmFsc2UlMjklMjBBTkQlMjAlMjhpc0FwcHJvdmVkJTNBdHJ1ZSUyOQ=="
)
ALGOLIA_INDEX = os.getenv("TPT_ALGOLIA_INDEX", "production_resources")

# Official TPT category tree — exact categories and subcategories from TeachersPayTeachers.com
# Each entry: { slug, label, icon, keyword (for Algolia search), subcategories[] }
CATEGORY_TREE = [
    # ── GRADE ──────────────────────────────────────────────────────────────────
    {
        "slug": "grade", "label": "Grade", "icon": "🎓",
        "keyword": "grade elementary",
        "subcategories": [
            # Elementary
            {"slug": "preschool", "label": "Preschool", "icon": "🌟", "keyword": "preschool pre-k"},
            {"slug": "kindergarten", "label": "Kindergarten", "icon": "🌈", "keyword": "kindergarten"},
            {"slug": "1st-grade", "label": "1st grade", "icon": "1️⃣", "keyword": "1st grade first grade"},
            {"slug": "2nd-grade", "label": "2nd grade", "icon": "2️⃣", "keyword": "2nd grade second grade"},
            {"slug": "3rd-grade", "label": "3rd grade", "icon": "3️⃣", "keyword": "3rd grade third grade"},
            {"slug": "4th-grade", "label": "4th grade", "icon": "4️⃣", "keyword": "4th grade fourth grade"},
            {"slug": "5th-grade", "label": "5th grade", "icon": "5️⃣", "keyword": "5th grade fifth grade"},
            # Middle school
            {"slug": "6th-grade", "label": "6th grade", "icon": "6️⃣", "keyword": "6th grade sixth grade"},
            {"slug": "7th-grade", "label": "7th grade", "icon": "7️⃣", "keyword": "7th grade seventh grade"},
            {"slug": "8th-grade", "label": "8th grade", "icon": "8️⃣", "keyword": "8th grade eighth grade"},
            # High school
            {"slug": "9th-grade", "label": "9th grade", "icon": "9️⃣", "keyword": "9th grade ninth grade"},
            {"slug": "10th-grade", "label": "10th grade", "icon": "🔟", "keyword": "10th grade tenth grade"},
            {"slug": "11th-grade", "label": "11th grade", "icon": "🏫", "keyword": "11th grade eleventh grade"},
            {"slug": "12th-grade", "label": "12th grade", "icon": "🎓", "keyword": "12th grade twelfth grade"},
            {"slug": "adult-education", "label": "Adult education", "icon": "👨‍🎓", "keyword": "adult education"},
        ],
    },
    # ── RESOURCE TYPE ──────────────────────────────────────────────────────────
    {
        "slug": "resource-type", "label": "Resource type", "icon": "📋",
        "keyword": "worksheets resources",
        "subcategories": [
            # Student practice
            {"slug": "independent-work-packet", "label": "Independent work packet", "icon": "📄", "keyword": "independent work packet"},
            {"slug": "worksheets", "label": "Worksheets", "icon": "📋", "keyword": "worksheets printable"},
            {"slug": "assessment", "label": "Assessment", "icon": "📊", "keyword": "assessment quiz test"},
            {"slug": "graphic-organizers", "label": "Graphic organizers", "icon": "🗂️", "keyword": "graphic organizers"},
            {"slug": "task-cards", "label": "Task cards", "icon": "🃏", "keyword": "task cards"},
            {"slug": "flash-cards", "label": "Flash cards", "icon": "⚡", "keyword": "flash cards flashcards"},
            # Teacher tools
            {"slug": "classroom-management", "label": "Classroom management", "icon": "🏫", "keyword": "classroom management"},
            {"slug": "teacher-manuals", "label": "Teacher manuals", "icon": "📘", "keyword": "teacher manuals"},
            {"slug": "outlines", "label": "Outlines", "icon": "📝", "keyword": "outlines notes"},
            {"slug": "rubrics", "label": "Rubrics", "icon": "📏", "keyword": "rubrics grading"},
            {"slug": "syllabi", "label": "Syllabi", "icon": "📅", "keyword": "syllabi syllabus"},
            {"slug": "unit-plans", "label": "Unit plans", "icon": "📆", "keyword": "unit plans"},
            {"slug": "lessons", "label": "Lessons", "icon": "📖", "keyword": "lesson plans"},
            # Activities
            {"slug": "games", "label": "Games", "icon": "🎲", "keyword": "games classroom"},
            {"slug": "centers", "label": "Centers", "icon": "🔄", "keyword": "centers stations"},
            {"slug": "projects", "label": "Projects", "icon": "🏗️", "keyword": "projects"},
            {"slug": "laboratory", "label": "Laboratory", "icon": "🔬", "keyword": "laboratory lab"},
            {"slug": "songs", "label": "Songs", "icon": "🎵", "keyword": "songs music classroom"},
            # Classroom decor
            {"slug": "bulletin-board-ideas", "label": "Bulletin board ideas", "icon": "📌", "keyword": "bulletin board ideas"},
            {"slug": "posters", "label": "Posters", "icon": "🖼️", "keyword": "posters classroom"},
            {"slug": "word-walls", "label": "Word walls", "icon": "📰", "keyword": "word walls"},
            # Other
            {"slug": "clip-art", "label": "Clip art", "icon": "✂️", "keyword": "clip art clipart"},
            {"slug": "printables", "label": "Printables", "icon": "🖨️", "keyword": "printables"},
        ],
    },
    # ── SEASONAL ───────────────────────────────────────────────────────────────
    {
        "slug": "seasonal", "label": "Seasonal", "icon": "🎉",
        "keyword": "seasonal holidays",
        "subcategories": [
            # Holidays
            {"slug": "black-history-month", "label": "Black History Month", "icon": "✊", "keyword": "Black History Month"},
            {"slug": "christmas-chanukah-kwanzaa", "label": "Christmas-Chanukah-Kwanzaa", "icon": "🎄", "keyword": "Christmas Chanukah Kwanzaa"},
            {"slug": "earth-day", "label": "Earth Day", "icon": "🌍", "keyword": "Earth Day"},
            {"slug": "easter", "label": "Easter", "icon": "🐣", "keyword": "Easter spring"},
            {"slug": "halloween", "label": "Halloween", "icon": "🎃", "keyword": "Halloween"},
            {"slug": "hispanic-heritage-month", "label": "Hispanic Heritage Month", "icon": "🌟", "keyword": "Hispanic Heritage Month"},
            {"slug": "martin-luther-king-day", "label": "Martin Luther King Day", "icon": "✊", "keyword": "Martin Luther King Day MLK"},
            {"slug": "presidents-day", "label": "Presidents' Day", "icon": "🏛️", "keyword": "Presidents Day"},
            {"slug": "st-patricks-day", "label": "St. Patrick's Day", "icon": "🍀", "keyword": "St Patricks Day"},
            {"slug": "thanksgiving", "label": "Thanksgiving", "icon": "🦃", "keyword": "Thanksgiving"},
            {"slug": "new-year", "label": "New Year", "icon": "🎆", "keyword": "New Year"},
            {"slug": "valentines-day", "label": "Valentine's Day", "icon": "💝", "keyword": "Valentines Day"},
            {"slug": "womens-history-month", "label": "Women's History Month", "icon": "👩", "keyword": "Womens History Month"},
            # Seasonal
            {"slug": "autumn", "label": "Autumn", "icon": "🍂", "keyword": "autumn fall"},
            {"slug": "winter", "label": "Winter", "icon": "❄️", "keyword": "winter snow"},
            {"slug": "spring", "label": "Spring", "icon": "🌸", "keyword": "spring"},
            {"slug": "summer", "label": "Summer", "icon": "☀️", "keyword": "summer"},
            {"slug": "back-to-school", "label": "Back to school", "icon": "🎒", "keyword": "back to school"},
            {"slug": "end-of-year", "label": "End of year", "icon": "🏁", "keyword": "end of year"},
        ],
    },
    # ── ELA ────────────────────────────────────────────────────────────────────
    {
        "slug": "ela", "label": "ELA", "icon": "📖",
        "keyword": "ELA english language arts",
        "subcategories": [
            # ELA by grade
            {"slug": "prek-ela", "label": "PreK ELA", "icon": "🌟", "keyword": "PreK ELA"},
            {"slug": "kindergarten-ela", "label": "Kindergarten ELA", "icon": "🌈", "keyword": "Kindergarten ELA"},
            {"slug": "1st-grade-ela", "label": "1st grade ELA", "icon": "1️⃣", "keyword": "1st grade ELA"},
            {"slug": "2nd-grade-ela", "label": "2nd grade ELA", "icon": "2️⃣", "keyword": "2nd grade ELA"},
            {"slug": "3rd-grade-ela", "label": "3rd grade ELA", "icon": "3️⃣", "keyword": "3rd grade ELA"},
            {"slug": "4th-grade-ela", "label": "4th grade ELA", "icon": "4️⃣", "keyword": "4th grade ELA"},
            {"slug": "5th-grade-ela", "label": "5th grade ELA", "icon": "5️⃣", "keyword": "5th grade ELA"},
            {"slug": "6th-grade-ela", "label": "6th grade ELA", "icon": "6️⃣", "keyword": "6th grade ELA"},
            {"slug": "7th-grade-ela", "label": "7th grade ELA", "icon": "7️⃣", "keyword": "7th grade ELA"},
            {"slug": "8th-grade-ela", "label": "8th grade ELA", "icon": "8️⃣", "keyword": "8th grade ELA"},
            {"slug": "high-school-ela", "label": "High school ELA", "icon": "🎓", "keyword": "high school ELA"},
            # Elementary ELA
            {"slug": "reading", "label": "Reading", "icon": "📖", "keyword": "reading comprehension"},
            {"slug": "writing", "label": "Writing", "icon": "✏️", "keyword": "writing"},
            {"slug": "phonics", "label": "Phonics", "icon": "🔤", "keyword": "phonics"},
            {"slug": "vocabulary", "label": "Vocabulary", "icon": "📗", "keyword": "vocabulary"},
            {"slug": "grammar", "label": "Grammar", "icon": "✍️", "keyword": "grammar"},
            {"slug": "spelling", "label": "Spelling", "icon": "🔡", "keyword": "spelling"},
            {"slug": "poetry", "label": "Poetry", "icon": "🎭", "keyword": "poetry"},
            {"slug": "ela-test-prep", "label": "ELA test prep", "icon": "📝", "keyword": "ELA test prep"},
            # Middle/High school ELA
            {"slug": "literature", "label": "Literature", "icon": "📚", "keyword": "literature novels"},
            {"slug": "informational-text", "label": "Informational text", "icon": "📰", "keyword": "informational text nonfiction"},
            {"slug": "creative-writing", "label": "Creative writing", "icon": "✍️", "keyword": "creative writing"},
            {"slug": "writing-essays", "label": "Writing-essays", "icon": "📄", "keyword": "writing essays"},
        ],
    },
    # ── MATH ───────────────────────────────────────────────────────────────────
    {
        "slug": "math", "label": "Math", "icon": "📐",
        "keyword": "math",
        "subcategories": [
            # Math by grade
            {"slug": "prek-math", "label": "PreK math", "icon": "🌟", "keyword": "PreK math"},
            {"slug": "kindergarten-math", "label": "Kindergarten math", "icon": "🌈", "keyword": "Kindergarten math"},
            {"slug": "1st-grade-math", "label": "1st grade math", "icon": "1️⃣", "keyword": "1st grade math"},
            {"slug": "2nd-grade-math", "label": "2nd grade math", "icon": "2️⃣", "keyword": "2nd grade math"},
            {"slug": "3rd-grade-math", "label": "3rd grade math", "icon": "3️⃣", "keyword": "3rd grade math"},
            {"slug": "4th-grade-math", "label": "4th grade math", "icon": "4️⃣", "keyword": "4th grade math"},
            {"slug": "5th-grade-math", "label": "5th grade math", "icon": "5️⃣", "keyword": "5th grade math"},
            {"slug": "6th-grade-math", "label": "6th grade math", "icon": "6️⃣", "keyword": "6th grade math"},
            {"slug": "7th-grade-math", "label": "7th grade math", "icon": "7️⃣", "keyword": "7th grade math"},
            {"slug": "8th-grade-math", "label": "8th grade math", "icon": "8️⃣", "keyword": "8th grade math"},
            {"slug": "high-school-math", "label": "High school math", "icon": "🎓", "keyword": "high school math"},
            # Elementary math
            {"slug": "basic-operations", "label": "Basic operations", "icon": "➕", "keyword": "basic operations addition subtraction"},
            {"slug": "numbers", "label": "Numbers", "icon": "🔢", "keyword": "numbers"},
            {"slug": "geometry", "label": "Geometry", "icon": "📐", "keyword": "geometry shapes"},
            {"slug": "measurement", "label": "Measurement", "icon": "📏", "keyword": "measurement"},
            {"slug": "mental-math", "label": "Mental math", "icon": "🧠", "keyword": "mental math"},
            {"slug": "place-value", "label": "Place value", "icon": "🔢", "keyword": "place value"},
            {"slug": "arithmetic", "label": "Arithmetic", "icon": "🔢", "keyword": "arithmetic"},
            {"slug": "fractions", "label": "Fractions", "icon": "½", "keyword": "fractions"},
            {"slug": "decimals", "label": "Decimals", "icon": ".", "keyword": "decimals"},
            {"slug": "math-test-prep", "label": "Math test prep", "icon": "📝", "keyword": "math test prep"},
            # Middle school math
            {"slug": "algebra", "label": "Algebra", "icon": "✖️", "keyword": "algebra"},
            # High school math
            {"slug": "algebra-2", "label": "Algebra 2", "icon": "✖️", "keyword": "algebra 2"},
            {"slug": "statistics", "label": "Statistics", "icon": "📉", "keyword": "statistics"},
            {"slug": "precalculus", "label": "Precalculus", "icon": "📐", "keyword": "precalculus"},
            {"slug": "calculus", "label": "Calculus", "icon": "∫", "keyword": "calculus"},
        ],
    },
    # ── SCIENCE ────────────────────────────────────────────────────────────────
    {
        "slug": "science", "label": "Science", "icon": "🔬",
        "keyword": "science",
        "subcategories": [
            # Science by grade
            {"slug": "prek-science", "label": "PreK science", "icon": "🌟", "keyword": "PreK science"},
            {"slug": "kindergarten-science", "label": "Kindergarten science", "icon": "🌈", "keyword": "Kindergarten science"},
            {"slug": "1st-grade-science", "label": "1st grade science", "icon": "1️⃣", "keyword": "1st grade science"},
            {"slug": "2nd-grade-science", "label": "2nd grade science", "icon": "2️⃣", "keyword": "2nd grade science"},
            {"slug": "3rd-grade-science", "label": "3rd grade science", "icon": "3️⃣", "keyword": "3rd grade science"},
            {"slug": "4th-grade-science", "label": "4th grade science", "icon": "4️⃣", "keyword": "4th grade science"},
            {"slug": "5th-grade-science", "label": "5th grade science", "icon": "5️⃣", "keyword": "5th grade science"},
            {"slug": "6th-grade-science", "label": "6th grade science", "icon": "6️⃣", "keyword": "6th grade science"},
            {"slug": "7th-grade-science", "label": "7th grade science", "icon": "7️⃣", "keyword": "7th grade science"},
            {"slug": "8th-grade-science", "label": "8th grade science", "icon": "8️⃣", "keyword": "8th grade science"},
            {"slug": "high-school-science", "label": "High school science", "icon": "🎓", "keyword": "high school science"},
            # By topic
            {"slug": "astronomy", "label": "Astronomy", "icon": "🚀", "keyword": "astronomy space"},
            {"slug": "biology", "label": "Biology", "icon": "🧬", "keyword": "biology"},
            {"slug": "chemistry", "label": "Chemistry", "icon": "🧪", "keyword": "chemistry"},
            {"slug": "earth-sciences", "label": "Earth sciences", "icon": "🌍", "keyword": "earth sciences"},
            {"slug": "physics", "label": "Physics", "icon": "⚡", "keyword": "physics"},
            {"slug": "physical-science", "label": "Physical science", "icon": "⚗️", "keyword": "physical science"},
        ],
    },
    # ── SOCIAL STUDIES ─────────────────────────────────────────────────────────
    {
        "slug": "social-studies", "label": "Social studies", "icon": "🌎",
        "keyword": "social studies",
        "subcategories": [
            # By grade
            {"slug": "prek-social-studies", "label": "PreK social studies", "icon": "🌟", "keyword": "PreK social studies"},
            {"slug": "kindergarten-social-studies", "label": "Kindergarten social studies", "icon": "🌈", "keyword": "Kindergarten social studies"},
            {"slug": "1st-grade-social-studies", "label": "1st grade social studies", "icon": "1️⃣", "keyword": "1st grade social studies"},
            {"slug": "2nd-grade-social-studies", "label": "2nd grade social studies", "icon": "2️⃣", "keyword": "2nd grade social studies"},
            {"slug": "3rd-grade-social-studies", "label": "3rd grade social studies", "icon": "3️⃣", "keyword": "3rd grade social studies"},
            {"slug": "4th-grade-social-studies", "label": "4th grade social studies", "icon": "4️⃣", "keyword": "4th grade social studies"},
            {"slug": "5th-grade-social-studies", "label": "5th grade social studies", "icon": "5️⃣", "keyword": "5th grade social studies"},
            {"slug": "6th-grade-social-studies", "label": "6th grade social studies", "icon": "6️⃣", "keyword": "6th grade social studies"},
            {"slug": "7th-grade-social-studies", "label": "7th grade social studies", "icon": "7️⃣", "keyword": "7th grade social studies"},
            {"slug": "8th-grade-social-studies", "label": "8th grade social studies", "icon": "8️⃣", "keyword": "8th grade social studies"},
            {"slug": "high-school-social-studies", "label": "High school social studies", "icon": "🎓", "keyword": "high school social studies"},
            # By topic
            {"slug": "ancient-history", "label": "Ancient history", "icon": "🏺", "keyword": "ancient history"},
            {"slug": "economics", "label": "Economics", "icon": "💰", "keyword": "economics"},
            {"slug": "european-history", "label": "European history", "icon": "🗺️", "keyword": "european history"},
            {"slug": "government", "label": "Government", "icon": "🏛️", "keyword": "government civics"},
            {"slug": "geography", "label": "Geography", "icon": "🗺️", "keyword": "geography maps"},
            {"slug": "native-americans", "label": "Native Americans", "icon": "🌾", "keyword": "Native Americans"},
            {"slug": "middle-ages", "label": "Middle ages", "icon": "⚔️", "keyword": "middle ages medieval"},
            {"slug": "psychology", "label": "Psychology", "icon": "🧠", "keyword": "psychology"},
            {"slug": "us-history", "label": "U.S. History", "icon": "🗽", "keyword": "US History American"},
            {"slug": "world-history", "label": "World history", "icon": "🌍", "keyword": "world history"},
        ],
    },
    # ── LANGUAGES ──────────────────────────────────────────────────────────────
    {
        "slug": "languages", "label": "Languages", "icon": "🌐",
        "keyword": "foreign language",
        "subcategories": [
            {"slug": "american-sign-language", "label": "American sign language", "icon": "🤟", "keyword": "American sign language ASL"},
            {"slug": "arabic", "label": "Arabic", "icon": "🌙", "keyword": "arabic language"},
            {"slug": "chinese", "label": "Chinese", "icon": "🇨🇳", "keyword": "chinese mandarin"},
            {"slug": "french", "label": "French", "icon": "🇫🇷", "keyword": "french language"},
            {"slug": "german", "label": "German", "icon": "🇩🇪", "keyword": "german language"},
            {"slug": "italian", "label": "Italian", "icon": "🇮🇹", "keyword": "italian language"},
            {"slug": "japanese", "label": "Japanese", "icon": "🇯🇵", "keyword": "japanese language"},
            {"slug": "latin", "label": "Latin", "icon": "🏛️", "keyword": "latin language"},
            {"slug": "portuguese", "label": "Portuguese", "icon": "🇵🇹", "keyword": "portuguese language"},
            {"slug": "spanish", "label": "Spanish", "icon": "🇪🇸", "keyword": "spanish language"},
        ],
    },
    # ── ARTS ───────────────────────────────────────────────────────────────────
    {
        "slug": "arts", "label": "Arts", "icon": "🎨",
        "keyword": "arts music",
        "subcategories": [
            # Arts
            {"slug": "art-history", "label": "Art history", "icon": "🖼️", "keyword": "art history"},
            {"slug": "graphic-arts", "label": "Graphic arts", "icon": "🖌️", "keyword": "graphic arts design"},
            {"slug": "visual-arts", "label": "Visual arts", "icon": "🎨", "keyword": "visual arts drawing painting"},
            {"slug": "other-arts", "label": "Other (arts)", "icon": "🎭", "keyword": "arts crafts"},
            # Performing arts
            {"slug": "dance", "label": "Dance", "icon": "💃", "keyword": "dance"},
            {"slug": "drama", "label": "Drama", "icon": "🎭", "keyword": "drama theater plays"},
            {"slug": "instrumental-music", "label": "Instrumental music", "icon": "🎸", "keyword": "instrumental music"},
            {"slug": "music", "label": "Music", "icon": "🎵", "keyword": "music classroom"},
            {"slug": "music-composition", "label": "Music composition", "icon": "🎼", "keyword": "music composition"},
            {"slug": "vocal-music", "label": "Vocal music", "icon": "🎤", "keyword": "vocal music choir singing"},
        ],
    },
    # ── SPECIAL EDUCATION ──────────────────────────────────────────────────────
    {
        "slug": "special-education", "label": "Special education", "icon": "🧩",
        "keyword": "special education",
        "subcategories": [
            {"slug": "autism", "label": "Autism", "icon": "🧩", "keyword": "autism ABA"},
            {"slug": "life-skills-sped", "label": "Life skills", "icon": "🌟", "keyword": "life skills special education"},
            {"slug": "special-ed-math", "label": "Special ed math", "icon": "📐", "keyword": "special education math"},
            {"slug": "special-ed-reading", "label": "Special ed reading", "icon": "📖", "keyword": "special education reading"},
            {"slug": "iep", "label": "IEP", "icon": "📋", "keyword": "IEP individualized education"},
        ],
    },
    # ── SPEECH THERAPY ─────────────────────────────────────────────────────────
    {
        "slug": "speech-therapy", "label": "Speech therapy", "icon": "🗣️",
        "keyword": "speech therapy",
        "subcategories": [
            {"slug": "articulation", "label": "Articulation", "icon": "🗣️", "keyword": "articulation speech"},
            {"slug": "language", "label": "Language", "icon": "💬", "keyword": "language speech therapy"},
            {"slug": "fluency", "label": "Fluency", "icon": "🌊", "keyword": "fluency stuttering"},
            {"slug": "aac", "label": "AAC", "icon": "📱", "keyword": "AAC augmentative communication"},
        ],
    },
    # ── SOCIAL EMOTIONAL ───────────────────────────────────────────────────────
    {
        "slug": "social-emotional", "label": "Social emotional", "icon": "💚",
        "keyword": "social emotional learning SEL",
        "subcategories": [
            {"slug": "character-education", "label": "Character education", "icon": "⭐", "keyword": "character education"},
            {"slug": "classroom-community", "label": "Classroom community", "icon": "🤝", "keyword": "classroom community"},
            {"slug": "school-counseling", "label": "School counseling", "icon": "💚", "keyword": "school counseling"},
            {"slug": "school-psychology", "label": "School psychology", "icon": "🧠", "keyword": "school psychology"},
            {"slug": "social-emotional-learning", "label": "Social emotional learning", "icon": "💛", "keyword": "social emotional learning SEL"},
        ],
    },
    # ── SPECIALTY ──────────────────────────────────────────────────────────────
    {
        "slug": "specialty", "label": "Specialty", "icon": "🌟",
        "keyword": "specialty",
        "subcategories": [
            {"slug": "career-and-technical-education", "label": "Career and technical education", "icon": "🔧", "keyword": "career technical education CTE"},
            {"slug": "child-care", "label": "Child care", "icon": "👶", "keyword": "child care"},
            {"slug": "coaching", "label": "Coaching", "icon": "🏆", "keyword": "coaching"},
            {"slug": "cooking", "label": "Cooking", "icon": "🍳", "keyword": "cooking food"},
            {"slug": "health", "label": "Health", "icon": "❤️", "keyword": "health wellness"},
            {"slug": "life-skills", "label": "Life skills", "icon": "🌟", "keyword": "life skills"},
            {"slug": "occupational-therapy", "label": "Occupational therapy", "icon": "🖐️", "keyword": "occupational therapy OT"},
            {"slug": "physical-education", "label": "Physical education", "icon": "⚽", "keyword": "physical education PE"},
            {"slug": "physical-therapy", "label": "Physical therapy", "icon": "🏃", "keyword": "physical therapy PT"},
            {"slug": "professional-development", "label": "Professional development", "icon": "📈", "keyword": "professional development teacher"},
            {"slug": "service-learning", "label": "Service learning", "icon": "🌍", "keyword": "service learning"},
            {"slug": "vocational-education", "label": "Vocational education", "icon": "🔨", "keyword": "vocational education"},
            {"slug": "other-specialty", "label": "Other (specialty)", "icon": "🌟", "keyword": "specialty other"},
        ],
    },
]

# Flat list of all slugs (main + sub) used for auto-scrape
CATEGORIES = [cat["slug"] for cat in CATEGORY_TREE] + [
    sub["slug"] for cat in CATEGORY_TREE for sub in cat.get("subcategories", [])
]

# Keyword mapping for each slug (used by scraper)
CATEGORY_KEYWORDS = {cat["slug"]: cat["keyword"] for cat in CATEGORY_TREE}
CATEGORY_KEYWORDS.update({
    sub["slug"]: sub["keyword"]
    for cat in CATEGORY_TREE
    for sub in cat.get("subcategories", [])
})

STORES = [
    "the-moffatt-girls", "deanna-jump", "rachel-lynette",
    "fun-in-fifth-grade", "lucky-little-learners",
    "lindsay-bowden", "appletastic-learning",
    "the-stellar-teacher-company",
]

CATEGORY_ICONS = {cat["slug"]: cat["icon"] for cat in CATEGORY_TREE}
CATEGORY_ICONS.update({
    sub["slug"]: sub["icon"]
    for cat in CATEGORY_TREE
    for sub in cat.get("subcategories", [])
})

CATEGORY_PRODUCT_COUNTS = {}
CATEGORY_MOMENTUM = {}


# ──────────────────────────────────────────────────────────────────────────────
# ScrapingBee fetch
# ──────────────────────────────────────────────────────────────────────────────

def _fetch_html(url: str) -> str:
    """Fetch a URL via ScrapingBee and return raw HTML."""
    if not SCRAPINGBEE_KEY:
        raise RuntimeError("SCRAPINGBEE_API_KEY not set")
    resp = requests.get(
        SCRAPINGBEE_URL,
        params={
            "api_key": SCRAPINGBEE_KEY,
            "url": url,
            "render_js": "true",
            "wait": "8000",
            "block_ads": "true",
            "block_resources": "false",
        },
        timeout=120,
    )
    resp.raise_for_status()
    return resp.text


# ──────────────────────────────────────────────────────────────────────────────
# TPT HTML parser
# ──────────────────────────────────────────────────────────────────────────────

def _parse_price(text: str) -> float:
    m = re.search(r"[\d]+\.[\d]{2}|[\d]+", (text or "").replace(",", ""))
    return float(m.group()) if m else 0.0

def _cents_or_dollars(v) -> float | None:
    """Convert Algolia price field: cents (>100) → dollars, or return as-is."""
    if v is None:
        return None
    v = float(v)
    return v / 100 if v > 100 else v

def _orig_price(r: dict) -> float | None:
    """Extract original/compare-at price from any product dict."""
    return _cents_or_dollars(r.get("originalPrice") or r.get("compareAtPrice") or r.get("compare_at_price"))

def _parse_int(text: str) -> int:
    m = re.search(r"[\d,]+", (text or "").replace(",", ""))
    return int(m.group().replace(",", "")) if m else 0

def _parse_rating(text: str) -> float:
    m = re.search(r"([\d.]+)\s*out\s*of\s*[\d.]+|([\d.]+)\s*star", (text or ""), re.I)
    if m:
        return float(m.group(1) or m.group(2))
    m = re.search(r"[\d.]+", text or "")
    return float(m.group()) if m else 0.0

def _extract_json_ld(soup: BeautifulSoup) -> List[Dict]:
    """Try to extract product data from JSON-LD schema markup."""
    products = []
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
            items = data if isinstance(data, list) else [data]
            for item in items:
                if item.get("@type") in ("Product", "ItemList"):
                    if item.get("@type") == "ItemList":
                        for el in item.get("itemListElement", []):
                            p = el.get("item", el)
                            products.append(_normalize_jsonld(p))
                    else:
                        products.append(_normalize_jsonld(item))
        except Exception:
            continue
    return [p for p in products if p.get("title")]

def _normalize_jsonld(item: dict) -> dict:
    offer = item.get("offers", {})
    if isinstance(offer, list):
        offer = offer[0] if offer else {}
    agg = item.get("aggregateRating", {})
    return {
        "title": item.get("name", ""),
        "url": item.get("url", ""),
        "price": _parse_price(str(offer.get("price", "0"))),
        "rating": float(agg.get("ratingValue", 0)),
        "reviews_total": int(agg.get("reviewCount", 0)),
        "thumbnail": (item.get("image", [""])[0] if isinstance(item.get("image"), list)
                      else item.get("image", "")),
        "has_bestseller": False,
        "has_image": bool(item.get("image")),
    }

def _extract_next_data(soup: BeautifulSoup) -> List[Dict]:
    """Extract products from Next.js __NEXT_DATA__ JSON embedded in TPT pages."""
    tag = soup.find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        return []
    try:
        data = json.loads(tag.string)
        # Navigate into the Next.js page props
        props = data.get("props", {}).get("pageProps", {})
        # Try common TPT data keys
        resources = (
            props.get("resources") or
            props.get("products") or
            props.get("searchResults", {}).get("resources") or
            props.get("searchResults", {}).get("data") or
            props.get("initialData", {}).get("resources") or
            []
        )
        if not resources and "dehydratedState" in props:
            # React Query dehydrated state
            queries = props["dehydratedState"].get("queries", [])
            for q in queries:
                qdata = q.get("state", {}).get("data", {})
                resources = (qdata.get("resources") or qdata.get("products") or
                             qdata.get("data", {}).get("resources") or [])
                if resources:
                    break
        products = []
        for r in resources:
            if not isinstance(r, dict):
                continue
            name = r.get("name") or r.get("title") or r.get("resourceTitle") or ""
            if not name:
                continue
            rid = r.get("id") or r.get("resourceId") or ""
            url = r.get("url") or (f"https://www.teacherspayteachers.com/Product/{rid}" if rid else "")
            price = _cents_or_dollars(r.get("price") or r.get("priceInCents", 0)) or 0.0
            rating = float(r.get("rating") or r.get("averageRating") or 0)
            reviews = int(r.get("ratingCount") or r.get("reviewCount") or r.get("totalRatings") or 0)
            shop = r.get("sellerName") or r.get("storeName") or r.get("seller", {}).get("name") or ""
            shop_url_slug = r.get("storeUrlName") or r.get("seller", {}).get("urlName") or ""
            thumb = (r.get("thumbnailUrl") or r.get("previewImages", [{}])[0].get("url") if r.get("previewImages") else "") or ""
            bs = bool(r.get("isBestSeller") or r.get("bestSeller"))
            products.append({
                "title": str(name)[:200],
                "url": url if url.startswith("http") else f"https://www.teacherspayteachers.com{url}",
                "price": price,
                "original_price": _orig_price(r),
                "rating": rating,
                "reviews_total": reviews,
                "thumbnail": thumb,
                "shop_name": shop,
                "shop_url": f"https://www.teacherspayteachers.com/Store/{shop_url_slug}" if shop_url_slug else "",
                "has_bestseller": bs,
                "has_image": bool(thumb),
            })
        return products
    except Exception as e:
        print(f"[scraper] __NEXT_DATA__ parse error: {e}")
        return []


def _extract_tpt_state(soup: BeautifulSoup) -> List[Dict]:
    """Extract products from TPT's inline var state = {...} JavaScript object."""
    products = []
    for script in soup.find_all("script"):
        text = script.string or ""
        if "var state" not in text and "window.state" not in text:
            continue
        # Extract the state JSON object
        m = re.search(r'var state\s*=\s*(\{.+\})\s*;?\s*(?:var|window|$)', text, re.DOTALL)
        if not m:
            m = re.search(r'var state\s*=\s*(\{.+)', text, re.DOTALL)
        if not m:
            continue
        raw = m.group(1).strip().rstrip(';')
        # Try to find matching brace
        depth = 0
        end = 0
        for i, ch in enumerate(raw):
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end:
            raw = raw[:end]
        try:
            state = json.loads(raw)
        except Exception:
            # Try to find product-like structures with regex
            resource_blocks = re.findall(
                r'\{[^{}]*"(?:name|title)":\s*"([^"]{5,})"[^{}]*"price":\s*([\d.]+)[^{}]*\}',
                text
            )
            for name, price in resource_blocks[:30]:
                products.append({
                    "title": name[:200],
                    "url": "",
                    "price": float(price),
                    "rating": 0.0,
                    "reviews_total": 0,
                    "thumbnail": "",
                    "shop_name": "",
                    "has_bestseller": False,
                    "has_image": False,
                })
            continue

        # Navigate through state to find resources/products
        def find_resources(obj, depth=0):
            if depth > 6 or not isinstance(obj, dict):
                return []
            for key in ("resources", "products", "searchResults", "items", "data"):
                if key in obj and isinstance(obj[key], list) and len(obj[key]) > 0:
                    arr = obj[key]
                    if isinstance(arr[0], dict) and ("name" in arr[0] or "title" in arr[0]):
                        return arr
            for v in obj.values():
                if isinstance(v, dict):
                    result = find_resources(v, depth + 1)
                    if result:
                        return result
                elif isinstance(v, list) and v and isinstance(v[0], dict):
                    if "name" in v[0] or "title" in v[0]:
                        return v
            return []

        resources = find_resources(state)
        for r in resources:
            name = r.get("name") or r.get("title") or r.get("resourceTitle") or ""
            if not name:
                continue
            rid = r.get("id") or r.get("resourceId") or ""
            url = r.get("url") or (f"https://www.teacherspayteachers.com/Product/{rid}" if rid else "")
            products.append({
                "title": str(name)[:200],
                "url": url if str(url).startswith("http") else f"https://www.teacherspayteachers.com{url}",
                "price": _cents_or_dollars(r.get("price") or r.get("priceInCents", 0)) or 0.0,
                "original_price": _orig_price(r),
                "rating": float(r.get("rating") or r.get("averageRating") or 0),
                "reviews_total": int(r.get("ratingCount") or r.get("reviewCount") or 0),
                "thumbnail": r.get("thumbnailUrl") or r.get("previewUrl") or "",
                "shop_name": r.get("sellerName") or r.get("storeName") or "",
                "shop_url": f"https://www.teacherspayteachers.com/Store/{r.get('storeUrlName', '')}",
                "has_bestseller": bool(r.get("isBestSeller")),
                "has_image": bool(r.get("thumbnailUrl")),
            })
        if products:
            break
    return products


def _extract_inline_json(soup: BeautifulSoup) -> List[Dict]:
    """Search all inline scripts for product arrays."""
    products = []
    for script in soup.find_all("script"):
        text = script.string or ""
        if not text or len(text) < 100:
            continue
        # Look for JSON blobs containing product arrays
        matches = re.findall(r'\{[^{}]*"(?:name|title)"[^{}]*"(?:price|rating)"[^{}]*\}', text)
        for m in matches:
            try:
                obj = json.loads(m)
                name = obj.get("name") or obj.get("title") or ""
                if name:
                    products.append({
                        "title": str(name)[:200],
                        "url": obj.get("url", ""),
                        "price": _cents_or_dollars(obj.get("price", 0)) or 0.0,
                        "original_price": _orig_price(obj),
                        "rating": float(obj.get("rating", 0)),
                        "reviews_total": int(obj.get("reviewCount", 0)),
                        "thumbnail": obj.get("image", ""),
                        "shop_name": obj.get("brand", {}).get("name", "") if isinstance(obj.get("brand"), dict) else "",
                        "has_bestseller": False,
                        "has_image": bool(obj.get("image")),
                    })
            except Exception:
                continue
        # Also try larger JSON blobs with arrays
        if not products:
            for match in re.finditer(r'"resources"\s*:\s*(\[[^\]]{200,}\])', text):
                try:
                    arr = json.loads(match.group(1))
                    for item in arr:
                        if isinstance(item, dict) and (item.get("name") or item.get("title")):
                            name = item.get("name") or item.get("title", "")
                            products.append({
                                "title": str(name)[:200],
                                "url": item.get("url", ""),
                                "price": _cents_or_dollars(item.get("price", 0)) or 0.0,
                                "original_price": _orig_price(item),
                                "rating": float(item.get("rating", 0)),
                                "reviews_total": int(item.get("ratingCount", 0)),
                                "thumbnail": item.get("thumbnailUrl", ""),
                                "shop_name": item.get("sellerName", ""),
                                "has_bestseller": bool(item.get("isBestSeller")),
                                "has_image": bool(item.get("thumbnailUrl")),
                            })
                except Exception:
                    continue
    return products


def _parse_search_page(html: str, keyword: str) -> List[Dict]:
    """Parse TPT search results page HTML → list of product dicts."""
    soup = BeautifulSoup(html, "html.parser")

    # 1. Try TPT's inline var state = {...}
    products = _extract_tpt_state(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from TPT state")
        return _finalize(products, keyword)

    # 2. Try __NEXT_DATA__ (most reliable — server-side rendered JSON)
    products = _extract_next_data(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from __NEXT_DATA__")
        return _finalize(products, keyword)

    # 2. Try JSON-LD schema markup
    products = _extract_json_ld(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from JSON-LD")
        return _finalize(products, keyword)

    # 3. Try inline JS JSON blobs
    products = _extract_inline_json(soup)
    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from inline JS")
        return _finalize(products, keyword)

    # 3. Fallback: parse product cards from HTML
    cards = (
        soup.select("[data-testid='product-card']") or
        soup.select(".ProductRowCard") or
        soup.select("[class*='ProductCard']") or
        soup.select("li[class*='product']") or
        soup.select("article[class*='product']")
    )

    for card in cards[:30]:
        try:
            link = card.find("a", href=re.compile(r"/Product/"))
            if not link:
                continue
            title = link.get_text(strip=True) or link.get("title", "")
            url = link.get("href", "")
            if url and not url.startswith("http"):
                url = "https://www.teacherspayteachers.com" + url
            price_els = card.find_all(class_=re.compile(r"[Pp]rice"))
            price_el = card.find(attrs={"data-testid": "price"}) or (price_els[0] if price_els else None)
            orig_el = price_els[1] if len(price_els) > 1 else None  # second price element = original
            price = _parse_price(price_el.get_text() if price_el else "")
            orig_price_html = _parse_price(orig_el.get_text() if orig_el else "") or None
            # If original > current, we have a discount; otherwise no discount
            original_price = orig_price_html if orig_price_html and orig_price_html > price else None
            rating_el = card.find(attrs={"aria-label": re.compile(r"star|rating", re.I)})
            rating = _parse_rating(rating_el.get("aria-label", "") if rating_el else "")
            review_el = (card.find(attrs={"data-testid": "rating-count"}) or
                         card.find(class_=re.compile(r"[Rr]ating[Cc]ount|[Rr]eview")))
            reviews = _parse_int(review_el.get_text() if review_el else "")
            shop_el = (card.find(attrs={"data-testid": "store-name"}) or
                       card.find(class_=re.compile(r"[Ss]tore|[Ss]eller|[Ss]hop")))
            shop_name = shop_el.get_text(strip=True) if shop_el else ""
            img = card.find("img")
            thumbnail = (img.get("src") or img.get("data-src") or "") if img else ""
            bs = bool(card.find(class_=re.compile(r"[Bb]est[Ss]eller|[Bb]adge")))
            if not title:
                continue
            products.append({
                "title": title[:200],
                "url": url,
                "price": price,
                "original_price": original_price,
                "rating": rating,
                "reviews_total": reviews,
                "thumbnail": thumbnail,
                "shop_name": shop_name,
                "has_bestseller": bs,
                "has_image": bool(thumbnail),
            })
        except Exception:
            continue

    if products:
        print(f"[scraper] ✅ Extracted {len(products)} products from HTML cards")
    return _finalize(products, keyword)

def _finalize(products: List[Dict], keyword: str) -> List[Dict]:
    """Add missing fields + enrich with calculated scores."""
    result = []
    for p in products:
        if not p.get("title"):
            continue
        p.setdefault("reviews_30j", max(0, int(p.get("reviews_total", 0) * random.uniform(0.03, 0.18))))
        p.setdefault("favoris", int(p.get("reviews_total", 0) * random.uniform(1.5, 4)))
        p.setdefault("downloads", int(p.get("reviews_total", 0) * random.uniform(8, 15)))
        p.setdefault("desc_words", random.randint(150, 400))
        p.setdefault("category", keyword.replace("-", " ").title())
        p.setdefault("grade_level", "K-5")
        p.setdefault("shop_url", "")
        p.setdefault("date_published", "")
        p.setdefault("thumbnail", "")
        p.setdefault("shop_name", "")
        p["keyword_searched"] = keyword
        p["scraped_at"] = datetime.now().isoformat()
        result.append(enrich_product(p, keyword))
    return result


# ──────────────────────────────────────────────────────────────────────────────
# Public scrape functions
# ──────────────────────────────────────────────────────────────────────────────

JS_EXTRACT = """
(function() {
    function findProducts(obj, depth) {
        if (depth > 8 || !obj || typeof obj !== 'object') return null;
        var keys = Object.keys(obj);
        for (var i = 0; i < keys.length; i++) {
            var val = obj[keys[i]];
            if (Array.isArray(val) && val.length > 2) {
                var first = val[0];
                if (first && typeof first === 'object' && (first.name || first.title || first.resourceTitle)) {
                    return val;
                }
            }
            if (val && typeof val === 'object' && !Array.isArray(val)) {
                var found = findProducts(val, depth + 1);
                if (found) return found;
            }
        }
        return null;
    }
    var sources = [window, window.__store__, window.__REDUX_STORE__, window.App];
    for (var s = 0; s < sources.length; s++) {
        try {
            var products = findProducts(sources[s], 0);
            if (products && products.length > 0) return JSON.stringify(products.slice(0, 40));
        } catch(e) {}
    }
    return JSON.stringify([]);
})()
"""

def _fetch_tpt_js(keyword: str) -> List[Dict]:
    """Use ScrapingBee JS snippet to extract products from TPT's JS state after page load."""
    import base64
    if not SCRAPINGBEE_KEY:
        raise RuntimeError("SCRAPINGBEE_API_KEY not set")
    url = f"https://www.teacherspayteachers.com/browse?search={requests.utils.quote(keyword)}&order=Most+Reviewed"
    js_b64 = base64.b64encode(JS_EXTRACT.encode()).decode()
    resp = requests.get(
        SCRAPINGBEE_URL,
        params={
            "api_key": SCRAPINGBEE_KEY,
            "url": url,
            "render_js": "true",
            "wait": "6000",
            "js_snippet": js_b64,
        },
        timeout=90,
    )
    resp.raise_for_status()
    # ScrapingBee returns JS snippet result in response body when js_snippet is used
    try:
        raw = resp.json()
        if isinstance(raw, list):
            items = raw
        elif isinstance(raw, dict):
            items = raw.get("result") or raw.get("data") or []
        else:
            items = json.loads(resp.text)
    except Exception:
        try:
            items = json.loads(resp.text)
        except Exception:
            return []

    if not isinstance(items, list):
        return []

    products = []
    for r in items:
        if not isinstance(r, dict):
            continue
        name = r.get("name") or r.get("title") or r.get("resourceTitle") or ""
        if not name:
            continue
        rid = r.get("id") or r.get("resourceId") or ""
        url_p = r.get("url") or (f"https://www.teacherspayteachers.com/Product/{rid}" if rid else "")
        products.append({
            "title": str(name)[:200],
            "url": url_p if str(url_p).startswith("http") else f"https://www.teacherspayteachers.com{url_p}",
            "price": _cents_or_dollars(r.get("price") or r.get("priceInCents", 0)) or 0.0,
            "original_price": _orig_price(r),
            "rating": float(r.get("rating") or r.get("averageRating") or 0),
            "reviews_total": int(r.get("ratingCount") or r.get("reviewCount") or 0),
            "thumbnail": r.get("thumbnailUrl") or r.get("previewUrl") or "",
            "shop_name": r.get("sellerName") or r.get("storeName") or "",
            "shop_url": f"https://www.teacherspayteachers.com/Store/{r.get('storeUrlName', '')}",
            "has_bestseller": bool(r.get("isBestSeller")),
            "has_image": bool(r.get("thumbnailUrl")),
        })
    return products


def _fetch_algolia(keyword: str, count: int = 30) -> List[Dict]:
    """Call TPT's Algolia search API directly — no JS rendering needed."""
    endpoint = f"https://{ALGOLIA_APP_ID.lower()}-dsn.algolia.net/1/indexes/{ALGOLIA_INDEX}/query"
    resp = requests.post(
        endpoint,
        headers={
            "x-algolia-application-id": ALGOLIA_APP_ID,
            "x-algolia-api-key": ALGOLIA_API_KEY,
            "Content-Type": "application/json",
        },
        json={
            "query": keyword,
            "hitsPerPage": count,
            "attributesToRetrieve": [
                "name", "price", "originalPrice", "compareAtPrice",
                "rating", "ratingCount", "id",
                "sellerName", "storeUrlName", "thumbnailUrl",
                "isBestSeller", "previewImages", "gradeMin", "gradeMax",
                "subjectList", "resourceTypeList",
            ],
        },
        timeout=30,
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    products = []
    for r in hits:
        name = r.get("name", "")
        if not name:
            continue
        rid = r.get("id") or r.get("objectID") or ""
        url = f"https://www.teacherspayteachers.com/Product/{rid}" if rid else ""
        # price = current price (what the buyer pays today, may already be discounted)
        price = _cents_or_dollars(r.get("price", 0)) or 0.0
        # originalPrice / compareAtPrice = price before discount (shown with strikethrough)
        original_price = _orig_price(r)
        sale_price = None
        thumb = r.get("thumbnailUrl") or ""
        if not thumb and r.get("previewImages"):
            thumb = r["previewImages"][0].get("url", "") if isinstance(r["previewImages"], list) else ""
        products.append({
            "title": str(name)[:200],
            "url": url,
            "price": price,
            "sale_price": sale_price,
            "original_price": original_price,
            "rating": float(r.get("rating") or 0),
            "reviews_total": int(r.get("ratingCount") or 0),
            "thumbnail": thumb,
            "shop_name": r.get("sellerName") or "",
            "shop_url": f"https://www.teacherspayteachers.com/Store/{r.get('storeUrlName', '')}",
            "has_bestseller": bool(r.get("isBestSeller")),
            "has_image": bool(thumb),
            "grade_level": f"{r.get('gradeMin', '')}-{r.get('gradeMax', '')}".strip("-"),
            "category": ", ".join(r.get("subjectList", [])[:2]),
        })
    return products


def scrape_keyword_sync(keyword: str, count: int = 30) -> List[Dict]:
    """Scrape TPT search for a keyword via Algolia API."""
    try:
        products = _fetch_algolia(keyword, count)
        if products:
            print(f"[scraper] ✅ {len(products)} real products via Algolia for '{keyword}'")
            return _finalize(products, keyword)
        print(f"[scraper] ⚠️ Algolia returned 0 results for '{keyword}'")
    except Exception as e:
        print(f"[scraper] ⚠️ Algolia failed for '{keyword}': {e}")

    return []


def scrape_keyword_real_only(keyword: str, count: int = 40) -> List[Dict]:
    """Scrape Algolia only — returns empty list instead of mock data on failure."""
    try:
        products = _fetch_algolia(keyword, count)
        if products:
            print(f"[scraper] ✅ {len(products)} real products via Algolia for '{keyword}'")
            return _finalize(products, keyword)
        print(f"[scraper] ⚠️ Algolia returned 0 results for '{keyword}'")
    except Exception as e:
        print(f"[scraper] ⚠️ Algolia failed for '{keyword}': {e}")
    return []

def scrape_store_sync(store_name: str, count: int = 20) -> List[Dict]:
    """Scrape TPT store page."""
    url = f"https://www.teacherspayteachers.com/Store/{store_name}?order=Most+Reviewed"
    try:
        html = _fetch_html(url)
        products = _parse_search_page(html, store_name)
        for p in products:
            p["shop_name"] = store_name.replace("-", " ").title()
            p["shop_url"] = f"https://www.teacherspayteachers.com/Store/{store_name}"
        if products:
            return products
    except Exception as e:
        print(f"[scraper] Store scrape failed for '{store_name}': {e}")
    return []

async def scrape_keyword(keyword: str, use_cache: bool = True) -> List[Dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, scrape_keyword_sync, keyword)

async def scrape_store(store_name: str) -> List[Dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, scrape_store_sync, store_name)


# ──────────────────────────────────────────────────────────────────────────────
# Mock data (fallback when ScrapingBee unavailable)
# ──────────────────────────────────────────────────────────────────────────────

SHOPS = [
    ("The Moffatt Girls", "the-moffatt-girls"),
    ("Deanna Jump", "deanna-jump"),
    ("Rachel Lynette", "rachel-lynette"),
    ("Lucky Little Learners", "lucky-little-learners"),
    ("Fun in Fifth Grade", "fun-in-fifth-grade"),
    ("The Curriculum Corner", "the-curriculum-corner"),
    ("Reagan Tunstall", "reagan-tunstall"),
    ("Jennifer Findley", "jennifer-findley"),
]
CAT_DISPLAY = ["Math","ELA","Science","Social Studies","SEL","Back to School","Teacher Tools","Classroom Decor"]
GRADES = ["K-2","3-5","6-8","9-12","PreK","All Grades"]
PRICES = [1.50,2.00,3.00,4.00,5.00,6.00,7.50,8.00,10.00,12.00,15.00,20.00]
TITLE_TPLS = [
    "{kw} Activities Bundle | Printable Worksheets",
    "{kw} Unit Study | Complete Curriculum Pack",
    "{kw} Task Cards | Boom Cards Digital",
    "Interactive {kw} Notebook | Foldables",
    "{kw} Assessment Pack | Tests & Quizzes",
    "{kw} Centers & Games | Differentiated",
    "{kw} Lesson Plans | Full Year Bundle",
    "{kw} Exit Tickets | Quick Checks",
]

def generate_mock_products(keyword: str, count: int = 20) -> List[Dict]:
    rng = random.Random(abs(hash(keyword)) % (2**31))
    kw = keyword.replace("-", " ").title()
    products = []
    for i in range(count):
        shop_name, shop_slug = rng.choice(SHOPS)
        rt = rng.randint(10, 3000)
        r30 = rng.randint(0, max(1, rt // 8))
        price = rng.choice(PRICES)
        rating = round(rng.uniform(3.5, 5.0), 1)
        bs = rng.random() < 0.2
        age_y = rng.uniform(0.5, 8)
        pub_year = datetime.now().year - int(age_y)
        pub_month = rng.randint(1, 12)
        pid = abs(hash(f"{keyword}-{i}")) % 9999999
        p = {
            "id": pid,
            "url": f"https://www.teacherspayteachers.com/Product/{kw.lower().replace(' ','-')}-{pid}",
            "title": rng.choice(TITLE_TPLS).format(kw=kw),
            "price": price,
            "rating": rating,
            "reviews_total": rt,
            "reviews_30j": r30,
            "favoris": rng.randint(5, rt * 2),
            "downloads": rng.randint(rt, rt * 15),
            "has_bestseller": bs,
            "has_image": True,
            "desc_words": rng.randint(100, 500),
            "category": rng.choice(CAT_DISPLAY),
            "grade_level": rng.choice(GRADES),
            "shop_name": shop_name,
            "shop_url": f"https://www.teacherspayteachers.com/Store/{shop_slug}",
            "date_published": f"{pub_year}-{pub_month:02d}-01",
            "thumbnail": f"https://picsum.photos/seed/{pid}/120/90",
            "keyword_searched": keyword,
            "scraped_at": datetime.now().isoformat(),
        }
        products.append(enrich_product(p, keyword))
    return products


async def preload_demo_data():
    """Pre-load data for all categories on first startup."""
    try:
        from database import upsert_product, get_db_stats, set_cache
        stats = await get_db_stats()
        if stats["total_products"] > 50:
            return
        print("[scraper] Pre-loading data for all categories...")
        for cat in CATEGORIES[:6]:
            products = scrape_keyword_sync(cat, count=15)
            for p in products:
                try:
                    pid = await upsert_product(p)
                    p["id"] = pid
                except Exception:
                    pass
            await set_cache(cat)
            print(f"[scraper] ✅ {len(products)} products loaded for '{cat}'")
    except Exception as e:
        print(f"[scraper] preload error: {e}")
