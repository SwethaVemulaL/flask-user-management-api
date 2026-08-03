from flask import jsonify
from exceptions import (UserAlreadyExists,InvalidCredentials,UserNotFound)
from werkzeug.exceptions import RequestEntityTooLarge

def exception_error_handler(Flask_app):
    @Flask_app.errorhandler(UserAlreadyExists)
    def handling_user_exception(error):
        return jsonify(
            {
                "message":str(error)
            }
        ),400
    @Flask_app.errorhandler(InvalidCredentials)
    def handling_invalid_exception(error):
        return jsonify(
            {
                "message":str(error)
            }
        ),401
    @Flask_app.errorhandler(UserNotFound)
    def handling_usernot_found_exception(error):
        return jsonify(
            {
                "message":str(error)
            }
        ),400
    @Flask_app.errorhandler(RequestEntityTooLarge)
    def handling_large_file(error):
        return jsonify({
            "message":"file is too large, maximum file accept 2MB"
        }),413




    