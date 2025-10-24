from pomodoro import create_app

app = create_app()

if __name__ == "__main__":
	# 開発用途: flask run でも可 (FLASK_APP=app.py)
	app.run(debug=True)
