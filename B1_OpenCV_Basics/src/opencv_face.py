import cv2

# 1. 读取 images 文件夹下的 test.jpg
img = cv2.imread("../images/test.jpg")
if img is None:
    print("无法读取 ../images/test.jpg")
    exit(1)

height, width = img.shape[:2]

# 2. 裁剪左上角区域并保存（取左上角 1/4 大小）
crop = img[0:height // 2, 0:width // 2]
cv2.imwrite("../images/crop.jpg", crop)

# 3. 调整亮度和对比度并保存
# alpha 控制对比度，beta 控制亮度
bright = cv2.convertScaleAbs(img, alpha=1.5, beta=50)
cv2.imwrite("../images/bright.jpg", bright)

# 4. 对整张图进行高斯模糊并保存
blur = cv2.GaussianBlur(img, (15, 15), 0)
cv2.imwrite("../images/blur.jpg", blur)

# 5. 使用内置的 Haar 分类器检测人脸
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 检测人脸区域
faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

# 复制原图，对人脸区域进行高斯模糊
face_blur = img.copy()
for (x, y, w, h) in faces:
    roi = face_blur[y:y + h, x:x + w]
    roi = cv2.GaussianBlur(roi, (25, 25), 0)
    face_blur[y:y + h, x:x + w] = roi

# 保存人脸模糊后的结果
cv2.imwrite("../images/face_blur.jpg", face_blur)

print("处理完成，已保存 crop.jpg / bright.jpg / blur.jpg / face_blur.jpg 到 ../images/")
