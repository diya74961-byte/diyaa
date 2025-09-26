import streamlit as st
import hashlib
import datetime
import io
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors

# Register Algerian font if available, else fallback
try:
    pdfmetrics.registerFont(TTFont('Algerian', 'Algerian.ttf'))
    FONT_NAME = "Algerian"
except:
    FONT_NAME = "Helvetica-Bold"

# Blockchain setup
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        value = str(self.index) + str(self.timestamp) + str(self.data) + str(self.previous_hash)
        return hashlib.sha256(value.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), "Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_data):
        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), new_data, latest_block.hash)
        self.chain.append(new_block)
        return new_block

blockchain = Blockchain()

# Generate Attractive PDF Certificate
def generate_pdf_certificate(student_name, uid, course, date, cert_id):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Draw border
    c.setStrokeColor(colors.darkgoldenrod)
    c.setLineWidth(4)
    c.rect(20, 20, width-40, height-40)

    # Add Logo if available
    try:
        logo = ImageReader("Screenshot 2025-06-30 132830.png")
        c.drawImage(logo, 50, height - 140, width=100, height=80, mask='auto')
    except:
        pass

    # University Name
    c.setFont("Helvetica-Bold", 16)
    c.drawString(160, height - 100, "Chandigarh University")
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(160, height - 115, "Discover. Learn. Empower.")

    # Certificate Heading
    c.setFont(FONT_NAME, 32)
    c.drawCentredString(width/2, height - 180, "Certificate of Completion")

    # Decorative line
    c.setStrokeColor(colors.black)
    c.setLineWidth(2)
    c.line(150, height - 190, width - 150, height - 190)

    # Certificate Body
    c.setFont("Helvetica-Oblique", 14)
    c.drawCentredString(width/2, height - 250, "This is to certify that")

    c.setFont(FONT_NAME, 24)
    c.drawCentredString(width/2, height - 290, student_name)

    c.setFont("Helvetica", 14)
    c.drawCentredString(width/2, height - 330, f"UID: {uid}")
    c.drawCentredString(width/2, height - 360, f"has successfully completed the course")
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, height - 390, course)

    # Date and Certificate ID
    c.setFont("Helvetica", 12)
    c.drawString(80, 100, f"Date: {date}")
    c.drawRightString(width - 80, 100, f"Certificate ID: {cert_id}")

    # Signature placeholders
    c.line(80, 160, 200, 160)
    c.drawString(100, 145, "Dean/HOD")

    c.line(width - 200, 160, width - 80, 160)
    c.drawString(width - 180, 145, "Registrar")

    # Generate QR Code
    qr = qrcode.make(f"Certificate ID: {cert_id}\nName: {student_name}\nUID: {uid}\nCourse: {course}\nDate: {date}")
    qr_bytes = io.BytesIO()
    qr.save(qr_bytes, format="PNG")
    qr_bytes.seek(0)
    qr_img = ImageReader(qr_bytes)
    c.drawImage(qr_img, width - 150, 40, width=100, height=100)

    c.showPage()
    c.save()

    buffer.seek(0)
    return buffer

# Streamlit UI
st.title("🎓 Blockchain-based Certificate Verification")

menu = ["Issue Certificate", "View Blockchain"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Issue Certificate":
    st.subheader("Issue a New Certificate")

    name = st.text_input("Enter Student Name")
    uid = st.text_input("Enter Student UID (Mandatory)")
    course = st.text_input("Enter Course Name")
    date = st.date_input("Date of Issue", datetime.date.today())

    if st.button("Generate Certificate"):
        if not uid:
            st.error("UID is mandatory. Please enter UID.")
        else:
            cert_id = hashlib.sha256(f"{name}{uid}{course}{date}".encode()).hexdigest()[:10]
            data = {"name": name, "uid": uid, "course": course, "date": str(date), "cert_id": cert_id}
            blockchain.add_block(data)

            st.success("✅ Certificate Issued & Stored on Blockchain")

            pdf_file = generate_pdf_certificate(name, uid, course, date, cert_id)
            st.download_button("⬇️ Download Certificate (PDF)", pdf_file, file_name=f"{name}_certificate.pdf")

elif choice == "View Blockchain":
    st.subheader("Blockchain Ledger")
    for block in blockchain.chain:
        st.write(f"**Index:** {block.index}")
        st.write(f"**Timestamp:** {block.timestamp}")
        st.write(f"**Data:** {block.data}")
        st.write(f"**Hash:** {block.hash}")
        st.write(f"**Previous Hash:** {block.previous_hash}")
        st.markdown("---")
