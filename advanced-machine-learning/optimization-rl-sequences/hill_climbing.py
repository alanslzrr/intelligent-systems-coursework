# Assignment: Hill Climbing and Steepest Ascent
# Submission by: Alan Salazar and Yago Ramos Sanchez
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs

# For this exercise we are going to train a Perceptron model using two different optimization algorithms: Hill Climbing and Steepest Ascent.
# I already implemented the model and data generation for you, but you will need to fill in the blanks for the optimization algorithms and the scoring function.

# ==========================================
# 1. MODEL DEFINITION
# ==========================================
class Perceptron:
    def __init__(self, n_features):
        """
        Initializes the perceptron weights randomly.
        """
        self.w = np.random.randn(n_features)

    def predict(self, X):

        return np.sign(np.dot(X, self.w))


def get_data():
    # Passing a list to n_samples creates an explicitly imbalanced dataset (180 vs 20)
    # This prevents the model from "cheating" by just guessing the majority class!
    X, y = make_blobs(n_samples=[180, 20], n_features=10, cluster_std=1.5, random_state=42)
    y = np.where(y == 0, -1, 1)
    X_bias = np.c_[np.ones((X.shape[0], 1)), X]
    return X_bias, y


# ==========================================
# 2. SEARCH COMPONENTS
# ==========================================
def score_function(y_true, y_pred):
    """Computes balanced accuracy so the score isn't fooled by the class imbalance."""
    tp = np.sum((y_true == 1)  & (y_pred == 1))
    fn = np.sum((y_true == 1)  & (y_pred == -1))
    tn = np.sum((y_true == -1) & (y_pred == -1))
    fp = np.sum((y_true == -1) & (y_pred == 1))

    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0   # recall on minority class
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0   # recall on majority class
    return (sensitivity + specificity) / 2.0


def get_neighbors(w, num_neighbors, step_size=0.1):
    """Returns num_neighbors weight vectors by nudging w with small random noise."""
    return [w + np.random.randn(*w.shape) * step_size for _ in range(num_neighbors)]


# ==========================================
# 3. OPTIMIZATION ALGORITHMS
# ==========================================
def hill_climbing(model, X, y, n_iters=300):
    """Tries one random neighbor each step and moves to it if it's any better."""
    history = []
    current_score = score_function(y, model.predict(X))

    for _ in range(n_iters):
        saved_w = model.w.copy()

        # Generate and evaluate one random neighbor
        model.w = get_neighbors(saved_w, 1)[0]
        neighbor_score = score_function(y, model.predict(X))

        # Accept if the neighbor is at least as good; otherwise revert
        if neighbor_score >= current_score:
            current_score = neighbor_score
        else:
            model.w = saved_w

        history.append(current_score)

    return history


def steepest_ascent(model, X, y, n_iters=300, neighborhood_size=20):
    """Checks the whole neighborhood each step and always moves to the best neighbor found."""
    history = []
    current_score = score_function(y, model.predict(X))

    for _ in range(n_iters):
        saved_w = model.w.copy()
        neighbors = get_neighbors(saved_w, neighborhood_size)

        # Exhaustively evaluate every neighbor and track the best one
        best_w = saved_w
        best_score = current_score
        for neighbor_w in neighbors:
            model.w = neighbor_w
            neighbor_score = score_function(y, model.predict(X))
            if neighbor_score > best_score:
                best_score = neighbor_score
                best_w = neighbor_w.copy()

        # Move to the best neighbor found (stays put if none improved)
        model.w = best_w
        current_score = best_score
        history.append(current_score)

    return history


# ==========================================
# 4. EXECUTION & VISUALIZATION
# ==========================================
if __name__ == "__main__":
    np.random.seed(42)
    X, y = get_data()
    n_features = X.shape[1]

    # Initialize two identical models for a fair compArielon
    model_hc = Perceptron(n_features)
    model_sa = Perceptron(n_features)

    # Force both models to start at the exact same point in the search space
    model_sa.w = model_hc.w.copy()

    print("Running Hill Climbing...")
    hist_hc = hill_climbing(model_hc, X, y)

    print("Running Steepest Ascent...")
    hist_sa = steepest_ascent(model_sa, X, y)

    # Plotting convergence
    plt.figure(figsize=(8, 5))
    plt.plot(hist_hc, label="Hill Climbing", alpha=0.8, linewidth=2)
    plt.plot(hist_sa, label="Steepest Ascent", alpha=0.8, linewidth=2)
    plt.xlabel("Iteration")
    plt.ylabel("Score")
    plt.title("Optimization Convergence: Hill Climbing vs Steepest Ascent")
    plt.legend()
    plt.grid(True)
    plt.show()