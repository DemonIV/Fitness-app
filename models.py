class Trainer:
    """
    Antrenör nesnesini temsil eder.
    """
    def __init__(self, id=None, name=None, specialty=None, phone=None, email=None):
        self.id = id
        self.name = name
        self.specialty = specialty
        self.phone = phone
        self.email = email

    @staticmethod
    def from_row(row):
        return Trainer(row['id'], row['name'], row['specialty'], row['phone'], row['email'])


class Package:
    """
    Üyelik paketini temsil eder.
    """
    def __init__(self, id=None, name=None, duration_months=None, price=None, description=None):
        self.id = id
        self.name = name
        self.duration_months = duration_months
        self.price = price
        self.description = description

    @staticmethod
    def from_row(row):
        return Package(row['id'], row['name'], row['duration_months'], row['price'], row['description'])


class Member:
    """
    Spor salonu üyesini temsil eder.
    """
    def __init__(self, id=None, name=None, email=None, phone=None, gender=None, birth_date=None, trainer_id=None, package_id=None, join_date=None, end_date=None):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.gender = gender
        self.birth_date = birth_date
        self.trainer_id = trainer_id
        self.package_id = package_id
        self.join_date = join_date
        self.end_date = end_date

    @staticmethod
    def from_row(row):
        return Member(
            row['id'], row['name'], row['email'], row['phone'], 
            row['gender'], row['birth_date'], row['trainer_id'], 
            row['package_id'], row['join_date'], row.get('end_date')
        )


class Payment:
    """
    Ödeme işlemini temsil eder.
    """
    def __init__(self, id=None, member_id=None, amount=None, payment_date=None, payment_method=None):
        self.id = id
        self.member_id = member_id
        self.amount = amount
        self.payment_date = payment_date
        self.payment_method = payment_method

    @staticmethod
    def from_row(row):
        return Payment(row['id'], row['member_id'], row['amount'], row['payment_date'], row['payment_method'])
