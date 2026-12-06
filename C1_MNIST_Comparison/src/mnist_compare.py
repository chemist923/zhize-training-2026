import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
import matplotlib
matplotlib.use("Agg")  # 使用无界面后端，便于在服务器上保存图片
import matplotlib.pyplot as plt

# 设置随机种子，保证结果可复现
torch.manual_seed(42)

# 设备选择：优先使用 GPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 数据预处理：转为张量并归一化到 [0, 1]
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,)),  # MNIST 的均值和标准差
])

# 自动下载并加载 MNIST 数据集
train_dataset = datasets.MNIST(root="./data", train=True, download=True, transform=transform)
test_dataset = datasets.MNIST(root="./data", train=False, download=True, transform=transform)

train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)


class MLP(nn.Module):
    """全连接神经网络：784 -> 256 -> 128 -> 10"""
    def __init__(self):
        super(MLP, self).__init__()
        self.fc1 = nn.Linear(28 * 28, 256)
        self.fc2 = nn.Linear(256, 128)
        self.fc3 = nn.Linear(128, 10)

    def forward(self, x):
        x = x.view(x.size(0), -1)        # 展平为 (batch, 784)
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x


class CNN(nn.Module):
    """卷积神经网络：两层卷积 + 池化 + 全连接"""
    def __init__(self):
        super(CNN, self).__init__()
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.dropout = nn.Dropout(0.25)
        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.fc2 = nn.Linear(128, 10)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))  # (batch, 32, 14, 14)
        x = self.pool(F.relu(self.conv2(x)))  # (batch, 64, 7, 7)
        x = x.view(x.size(0), -1)             # 展平
        x = self.dropout(x)
        x = F.relu(self.fc1(x))
        x = self.fc2(x)
        return x


def train_and_eval(model, name):
    """训练并测试模型，返回每个 epoch 的 loss 和测试准确率"""
    model = model.to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.CrossEntropyLoss()

    train_losses = []
    test_accs = []

    for epoch in range(1, 4):  # 训练 3 个 Epoch
        # ---------- 训练阶段 ----------
        model.train()
        running_loss = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * images.size(0)

        avg_loss = running_loss / len(train_loader.dataset)
        train_losses.append(avg_loss)

        # ---------- 测试阶段 ----------
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in test_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                _, predicted = torch.max(outputs, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()

        acc = 100.0 * correct / total
        test_accs.append(acc)
        print(f"[{name}] Epoch {epoch}: Loss={avg_loss:.4f}, Test Accuracy={acc:.2f}%")

    return train_losses, test_accs


if __name__ == "__main__":
    print(f"使用设备: {device}")

    # 分别训练两个模型
    print("\n===== 训练 MLP =====")
    mlp_losses, mlp_accs = train_and_eval(MLP(), "MLP")

    print("\n===== 训练 CNN =====")
    cnn_losses, cnn_accs = train_and_eval(CNN(), "CNN")

    # 绘制 Loss 曲线
    epochs = [1, 2, 3]
    plt.figure()
    plt.plot(epochs, mlp_losses, marker="o", label="MLP")
    plt.plot(epochs, cnn_losses, marker="s", label="CNN")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title("Training Loss Curve")
    plt.legend()
    plt.grid(True)
    plt.savefig("loss_curve.png", dpi=150)
    plt.close()

    # 绘制准确率曲线
    plt.figure()
    plt.plot(epochs, mlp_accs, marker="o", label="MLP")
    plt.plot(epochs, cnn_accs, marker="s", label="CNN")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy (%)")
    plt.title("Test Accuracy Curve")
    plt.legend()
    plt.grid(True)
    plt.savefig("accuracy_curve.png", dpi=150)
    plt.close()

    print("\n曲线已保存为 loss_curve.png 和 accuracy_curve.png")
    print(f"最终 MLP 准确率: {mlp_accs[-1]:.2f}% (>95%: {mlp_accs[-1] > 95})")
    print(f"最终 CNN 准确率: {cnn_accs[-1]:.2f}% (>98%: {cnn_accs[-1] > 98})")
