"""
Country to States/Provinces mapping for organization forms.
"""

COUNTRIES_STATES = {
    'US': [
        ('Alabama', 'Alabama'), ('Alaska', 'Alaska'), ('Arizona', 'Arizona'),
        ('Arkansas', 'Arkansas'), ('California', 'California'), ('Colorado', 'Colorado'),
        ('Connecticut', 'Connecticut'), ('Delaware', 'Delaware'), ('Florida', 'Florida'),
        ('Georgia', 'Georgia'), ('Hawaii', 'Hawaii'), ('Idaho', 'Idaho'),
        ('Illinois', 'Illinois'), ('Indiana', 'Indiana'), ('Iowa', 'Iowa'),
        ('Kansas', 'Kansas'), ('Kentucky', 'Kentucky'), ('Louisiana', 'Louisiana'),
        ('Maine', 'Maine'), ('Maryland', 'Maryland'), ('Massachusetts', 'Massachusetts'),
        ('Michigan', 'Michigan'), ('Minnesota', 'Minnesota'), ('Mississippi', 'Mississippi'),
        ('Missouri', 'Missouri'), ('Montana', 'Montana'), ('Nebraska', 'Nebraska'),
        ('Nevada', 'Nevada'), ('New Hampshire', 'New Hampshire'), ('New Jersey', 'New Jersey'),
        ('New Mexico', 'New Mexico'), ('New York', 'New York'), ('North Carolina', 'North Carolina'),
        ('North Dakota', 'North Dakota'), ('Ohio', 'Ohio'), ('Oklahoma', 'Oklahoma'),
        ('Oregon', 'Oregon'), ('Pennsylvania', 'Pennsylvania'), ('Rhode Island', 'Rhode Island'),
        ('South Carolina', 'South Carolina'), ('South Dakota', 'South Dakota'), ('Tennessee', 'Tennessee'),
        ('Texas', 'Texas'), ('Utah', 'Utah'), ('Vermont', 'Vermont'),
        ('Virginia', 'Virginia'), ('Washington', 'Washington'), ('West Virginia', 'West Virginia'),
        ('Wisconsin', 'Wisconsin'), ('Wyoming', 'Wyoming'), ('District of Columbia', 'District of Columbia'),
    ],
    'CA': [
        ('Alberta', 'Alberta'), ('British Columbia', 'British Columbia'), ('Manitoba', 'Manitoba'),
        ('New Brunswick', 'New Brunswick'), ('Newfoundland and Labrador', 'Newfoundland and Labrador'),
        ('Northwest Territories', 'Northwest Territories'), ('Nova Scotia', 'Nova Scotia'),
        ('Nunavut', 'Nunavut'), ('Ontario', 'Ontario'), ('Prince Edward Island', 'Prince Edward Island'),
        ('Quebec', 'Quebec'), ('Saskatchewan', 'Saskatchewan'), ('Yukon', 'Yukon'),
    ],
    'GB': [
        ('England', 'England'), ('Scotland', 'Scotland'), ('Wales', 'Wales'),
        ('Northern Ireland', 'Northern Ireland'),
    ],
    'AU': [
        ('Australian Capital Territory', 'Australian Capital Territory'), ('New South Wales', 'New South Wales'),
        ('Northern Territory', 'Northern Territory'), ('Queensland', 'Queensland'),
        ('South Australia', 'South Australia'), ('Tasmania', 'Tasmania'),
        ('Victoria', 'Victoria'), ('Western Australia', 'Western Australia'),
    ],
    'NG': [
        ('Abia', 'Abia'), ('Adamawa', 'Adamawa'), ('Akwa Ibom', 'Akwa Ibom'),
        ('Anambra', 'Anambra'), ('Bauchi', 'Bauchi'), ('Bayelsa', 'Bayelsa'),
        ('Benue', 'Benue'), ('Borno', 'Borno'), ('Cross River', 'Cross River'),
        ('Delta', 'Delta'), ('Ebonyi', 'Ebonyi'), ('Edo', 'Edo'),
        ('Ekiti', 'Ekiti'), ('Enugu', 'Enugu'), ('Gombe', 'Gombe'),
        ('Imo', 'Imo'), ('Jigawa', 'Jigawa'), ('Kaduna', 'Kaduna'),
        ('Kano', 'Kano'), ('Katsina', 'Katsina'), ('Kebbi', 'Kebbi'),
        ('Kogi', 'Kogi'), ('Kwara', 'Kwara'), ('Lagos', 'Lagos'),
        ('Nasarawa', 'Nasarawa'), ('Niger', 'Niger'), ('Ogun', 'Ogun'),
        ('Ondo', 'Ondo'), ('Osun', 'Osun'), ('Oyo', 'Oyo'),
        ('Plateau', 'Plateau'), ('Rivers', 'Rivers'), ('Sokoto', 'Sokoto'),
        ('Taraba', 'Taraba'), ('Yobe', 'Yobe'), ('Zamfara', 'Zamfara'),
        ('Federal Capital Territory', 'Federal Capital Territory'),
    ],
    'IN': [
        ('Andhra Pradesh', 'Andhra Pradesh'), ('Arunachal Pradesh', 'Arunachal Pradesh'),
        ('Assam', 'Assam'), ('Bihar', 'Bihar'), ('Chhattisgarh', 'Chhattisgarh'),
        ('Goa', 'Goa'), ('Gujarat', 'Gujarat'), ('Haryana', 'Haryana'),
        ('Himachal Pradesh', 'Himachal Pradesh'), ('Jharkhand', 'Jharkhand'),
        ('Karnataka', 'Karnataka'), ('Kerala', 'Kerala'), ('Madhya Pradesh', 'Madhya Pradesh'),
        ('Maharashtra', 'Maharashtra'), ('Manipur', 'Manipur'), ('Meghalaya', 'Meghalaya'),
        ('Mizoram', 'Mizoram'), ('Nagaland', 'Nagaland'), ('Odisha', 'Odisha'),
        ('Punjab', 'Punjab'), ('Rajasthan', 'Rajasthan'), ('Sikkim', 'Sikkim'),
        ('Tamil Nadu', 'Tamil Nadu'), ('Telangana', 'Telangana'), ('Tripura', 'Tripura'),
        ('Uttar Pradesh', 'Uttar Pradesh'), ('Uttarakhand', 'Uttarakhand'),
        ('West Bengal', 'West Bengal'), ('Andaman and Nicobar Islands', 'Andaman and Nicobar Islands'),
        ('Chandigarh', 'Chandigarh'), ('Dadra and Nagar Haveli and Daman and Diu', 'Dadra and Nagar Haveli and Daman and Diu'),
        ('Delhi', 'Delhi'), ('Jammu and Kashmir', 'Jammu and Kashmir'),
        ('Ladakh', 'Ladakh'), ('Lakshadweep', 'Lakshadweep'), ('Puducherry', 'Puducherry'),
    ],
    'ZA': [
        ('Eastern Cape', 'Eastern Cape'), ('Free State', 'Free State'),
        ('Gauteng', 'Gauteng'), ('KwaZulu-Natal', 'KwaZulu-Natal'),
        ('Limpopo', 'Limpopo'), ('Mpumalanga', 'Mpumalanga'),
        ('Northern Cape', 'Northern Cape'), ('North West', 'North West'),
        ('Western Cape', 'Western Cape'),
    ],
    'KE': [
        ('Baringo', 'Baringo'), ('Bomet', 'Bomet'), ('Bungoma', 'Bungoma'),
        ('Busia', 'Busia'), ('Elgeyo-Marakwet', 'Elgeyo-Marakwet'), ('Embu', 'Embu'),
        ('Garissa', 'Garissa'), ('Homa Bay', 'Homa Bay'), ('Isiolo', 'Isiolo'),
        ('Kajiado', 'Kajiado'), ('Kakamega', 'Kakamega'), ('Kericho', 'Kericho'),
        ('Kiambu', 'Kiambu'), ('Kilifi', 'Kilifi'), ('Kirinyaga', 'Kirinyaga'),
        ('Kisii', 'Kisii'), ('Kisumu', 'Kisumu'), ('Kitui', 'Kitui'),
        ('Kwale', 'Kwale'), ('Laikipia', 'Laikipia'), ('Lamu', 'Lamu'),
        ('Machakos', 'Machakos'), ('Makueni', 'Makueni'), ('Mandera', 'Mandera'),
        ('Marsabit', 'Marsabit'), ('Meru', 'Meru'), ('Migori', 'Migori'),
        ('Mombasa', 'Mombasa'), ('Murang\'a', 'Murang\'a'), ('Nairobi', 'Nairobi'),
        ('Nakuru', 'Nakuru'), ('Nandi', 'Nandi'), ('Narok', 'Narok'),
        ('Nyamira', 'Nyamira'), ('Nyandarua', 'Nyandarua'), ('Nyeri', 'Nyeri'),
        ('Samburu', 'Samburu'), ('Siaya', 'Siaya'), ('Taita-Taveta', 'Taita-Taveta'),
        ('Tana River', 'Tana River'), ('Tharaka-Nithi', 'Tharaka-Nithi'),
        ('Trans Nzoia', 'Trans Nzoia'), ('Turkana', 'Turkana'), ('Uasin Gishu', 'Uasin Gishu'),
        ('Vihiga', 'Vihiga'), ('Wajir', 'Wajir'), ('West Pokot', 'West Pokot'),
    ],
    'GH': [
        ('Ahafo', 'Ahafo'), ('Ashanti', 'Ashanti'), ('Bono', 'Bono'),
        ('Bono East', 'Bono East'), ('Central', 'Central'), ('Eastern', 'Eastern'),
        ('Greater Accra', 'Greater Accra'), ('Northern', 'Northern'),
        ('North East', 'North East'), ('Oti', 'Oti'), ('Savannah', 'Savannah'),
        ('Upper East', 'Upper East'), ('Upper West', 'Upper West'),
        ('Volta', 'Volta'), ('Western', 'Western'), ('Western North', 'Western North'),
    ],
    'TZ': [
        ('Arusha', 'Arusha'), ('Dar es Salaam', 'Dar es Salaam'), ('Dodoma', 'Dodoma'),
        ('Geita', 'Geita'), ('Iringa', 'Iringa'), ('Kagera', 'Kagera'),
        ('Katavi', 'Katavi'), ('Kigoma', 'Kigoma'), ('Kilimanjaro', 'Kilimanjaro'),
        ('Lindi', 'Lindi'), ('Manyara', 'Manyara'), ('Mara', 'Mara'),
        ('Mbeya', 'Mbeya'), ('Mjini Magharibi', 'Mjini Magharibi'),
        ('Morogoro', 'Morogoro'), ('Mtwara', 'Mtwara'), ('Mwanza', 'Mwanza'),
        ('Njombe', 'Njombe'), ('Pemba North', 'Pemba North'), ('Pemba South', 'Pemba South'),
        ('Pwani', 'Pwani'), ('Rukwa', 'Rukwa'), ('Ruvuma', 'Ruvuma'),
        ('Shinyanga', 'Shinyanga'), ('Simiyu', 'Simiyu'), ('Singida', 'Singida'),
        ('Songwe', 'Songwe'), ('Tabora', 'Tabora'), ('Tanga', 'Tanga'),
        ('Zanzibar North', 'Zanzibar North'), ('Zanzibar South', 'Zanzibar South'),
        ('Zanzibar West', 'Zanzibar West'),
    ],
    'UG': [
        ('Abim', 'Abim'), ('Adjumani', 'Adjumani'), ('Agago', 'Agago'),
        ('Alebtong', 'Alebtong'), ('Amolatar', 'Amolatar'), ('Amudat', 'Amudat'),
        ('Amuria', 'Amuria'), ('Amuru', 'Amuru'), ('Apac', 'Apac'),
        ('Arua', 'Arua'), ('Budaka', 'Budaka'), ('Bududa', 'Bududa'),
        ('Bugiri', 'Bugiri'), ('Buhweju', 'Buhweju'), ('Buikwe', 'Buikwe'),
        ('Bukedea', 'Bukedea'), ('Bukomansimbi', 'Bukomansimbi'), ('Bukwo', 'Bukwo'),
        ('Bulambuli', 'Bulambuli'), ('Buliisa', 'Buliisa'), ('Bundibugyo', 'Bundibugyo'),
        ('Bushenyi', 'Bushenyi'), ('Busia', 'Busia'), ('Butaleja', 'Butaleja'),
        ('Butambala', 'Butambala'), ('Buvuma', 'Buvuma'), ('Buyende', 'Buyende'),
        ('Dokolo', 'Dokolo'), ('Gomba', 'Gomba'), ('Gulu', 'Gulu'),
        ('Hoima', 'Hoima'), ('Ibanda', 'Ibanda'), ('Iganga', 'Iganga'),
        ('Isingiro', 'Isingiro'), ('Jinja', 'Jinja'), ('Kaabong', 'Kaabong'),
        ('Kabale', 'Kabale'), ('Kabarole', 'Kabarole'), ('Kaberamaido', 'Kaberamaido'),
        ('Kalangala', 'Kalangala'), ('Kaliro', 'Kaliro'), ('Kalungu', 'Kalungu'),
        ('Kampala', 'Kampala'), ('Kamuli', 'Kamuli'), ('Kamwenge', 'Kamwenge'),
        ('Kanungu', 'Kanungu'), ('Kapchorwa', 'Kapchorwa'), ('Kasese', 'Kasese'),
        ('Katakwi', 'Katakwi'), ('Kayunga', 'Kayunga'), ('Kibaale', 'Kibaale'),
        ('Kiboga', 'Kiboga'), ('Kibuku', 'Kibuku'), ('Kiruhura', 'Kiruhura'),
        ('Kiryandongo', 'Kiryandongo'), ('Kisoro', 'Kisoro'), ('Kitgum', 'Kitgum'),
        ('Koboko', 'Koboko'), ('Kole', 'Kole'), ('Kotido', 'Kotido'),
        ('Kumi', 'Kumi'), ('Kween', 'Kween'), ('Kyankwanzi', 'Kyankwanzi'),
        ('Kyegegwa', 'Kyegegwa'), ('Kyenjojo', 'Kyenjojo'), ('Lamwo', 'Lamwo'),
        ('Lira', 'Lira'), ('Luuka', 'Luuka'), ('Luweero', 'Luweero'),
        ('Lwengo', 'Lwengo'), ('Lyantonde', 'Lyantonde'), ('Manafwa', 'Manafwa'),
        ('Maracha', 'Maracha'), ('Masaka', 'Masaka'), ('Masindi', 'Masindi'),
        ('Mayuge', 'Mayuge'), ('Mbale', 'Mbale'), ('Mbarara', 'Mbarara'),
        ('Mitooma', 'Mitooma'), ('Mityana', 'Mityana'), ('Moroto', 'Moroto'),
        ('Moyo', 'Moyo'), ('Mpigi', 'Mpigi'), ('Mubende', 'Mubende'),
        ('Mukono', 'Mukono'), ('Nakapiripirit', 'Nakapiripirit'), ('Nakaseke', 'Nakaseke'),
        ('Nakasongola', 'Nakasongola'), ('Namayingo', 'Namayingo'), ('Namisindwa', 'Namisindwa'),
        ('Namutumba', 'Namutumba'), ('Napak', 'Napak'), ('Nebbi', 'Nebbi'),
        ('Ngora', 'Ngora'), ('Ntoroko', 'Ntoroko'), ('Ntungamo', 'Ntungamo'),
        ('Nwoya', 'Nwoya'), ('Otuke', 'Otuke'), ('Oyam', 'Oyam'),
        ('Pader', 'Pader'), ('Pallisa', 'Pallisa'), ('Rakai', 'Rakai'),
        ('Rubirizi', 'Rubirizi'), ('Rukungiri', 'Rukungiri'), ('Sembabule', 'Sembabule'),
        ('Serere', 'Serere'), ('Sheema', 'Sheema'), ('Sironko', 'Sironko'),
        ('Soroti', 'Soroti'), ('Tororo', 'Tororo'), ('Wakiso', 'Wakiso'),
        ('Yumbe', 'Yumbe'), ('Zombo', 'Zombo'),
    ],
}

def get_states_for_country(country_code):
    """
    Get list of states/provinces for a given country code.
    
    Args:
        country_code: ISO 3166-1 alpha-2 country code (e.g., 'US', 'NG', 'CA')
    
    Returns:
        List of tuples (value, label) for state choices, or empty list if not found
    """
    return COUNTRIES_STATES.get(country_code.upper(), [])

def get_states_for_country_json(country_code):
    """
    Get states as JSON-serializable list for AJAX responses.
    
    Args:
        country_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        List of dictionaries with 'value' and 'label' keys
    """
    states = get_states_for_country(country_code)
    return [{'value': value, 'label': label} for value, label in states]

