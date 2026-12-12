from mongoengine import Document, StringField, EmailField

class Contact(Document):
    firstname = StringField(max_length=100, required=True)
    lastname = StringField(max_length=100, required=True)
    email = EmailField(required=True)
    message = StringField(required=True)
    
    def __str__(self):
        return f"{self.firstname} {self.lastname}"
