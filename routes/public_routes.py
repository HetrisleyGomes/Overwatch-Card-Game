from flask import blueprints, send_from_directory, render_template
from utils.json_utils import get_classes_lang, get_full_global_tips
from services.collection_service import get_all_cards_formated, get_all_sets_formated

from server import app

documents = blueprints.Blueprint('documents', __name__, static_folder='static', template_folder='templates')

@documents.route("/llms.txt")
def llms():
    return send_from_directory(app.static_folder, "llms.txt")

@documents.route("/robots.txt")
def robots():
    return send_from_directory(app.static_folder, "robots.txt")

@documents.route("/sitemap.xml")
def sitemap():
    return send_from_directory(app.static_folder, "sitemap.xml")

@documents.route("/manual")
@documents.route("/manual/<lang>")
def manual(lang = "br"):
    doc = get_full_global_tips(lang)
    return render_template('extras/manual.html', doc=doc)

@documents.route("/gallery")
@documents.route("/gallery/<lang>")
def gallery(lang = "br"):
    cartas = get_all_cards_formated(lang)
    classes_tips = get_classes_lang(lang)
    return render_template('extras/gallery.html', cartas=cartas, classes_tips=classes_tips, lang=lang)

@documents.route("/sets_gallery")
@documents.route("/sets_gallery/<lang>")
def sets_gallery(lang = "br"):
    sets = get_all_sets_formated(lang)
    return render_template('extras/sets_gallery.html', sets=sets, lang=lang)