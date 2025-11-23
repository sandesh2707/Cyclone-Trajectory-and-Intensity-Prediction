imagefile = request.files['imagefile']

    if imagefile and allowed_img(imagefile.filename):
        filename = secure_filename(imagefile.filename)
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        imagefile.save(image_path)

        image = cv2.imread(image_path)
        image = np.array(image)
        totensor = transforms.ToTensor()
        image = totensor(image)
        resize = transforms.Resize(size=(250, 250))
        image = resize(image)
        image = image.unsqueeze(0)
        predicted_intensity = torch.round(model(image)).item()
        print(predicted_intensity)