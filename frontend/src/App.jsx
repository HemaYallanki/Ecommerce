
import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

const PRODUCT_API = "http://127.0.0.1:8001";
const ORDER_API = "http://127.0.0.1:8002";

function App() {
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);
  const [orders, setOrders] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [form, setForm] = useState({
    id: "",
    name: "",
    price: "",
    stock: "",
  });

  const loadProducts = async () => {
    try {
      const response = await axios.get(`${PRODUCT_API}/products`);
      setProducts(response.data);
    } catch {
      setMessage("Unable to connect to Product API.");
    }
  };

  useEffect(() => {
    loadProducts();
  }, []);

  const addProduct = async (e) => {
    e.preventDefault();

    try {
      await axios.post(`${PRODUCT_API}/products`, {
        id: Number(form.id),
        name: form.name,
        price: Number(form.price),
        stock: Number(form.stock),
      });

      setForm({ id: "", name: "", price: "", stock: "" });
      setMessage("Product added successfully!");
      loadProducts();
    } catch (error) {
      setMessage(
        error.response?.data?.detail || "Unable to add product."
      );
    }
  };

  const addToCart = (product) => {
    setCart((current) => {
      const existing = current.find((item) => item.id === product.id);

      if (existing) {
        if (existing.quantity >= product.stock) {
          setMessage("Maximum available stock reached.");
          return current;
        }

        return current.map((item) =>
          item.id === product.id
            ? { ...item, quantity: item.quantity + 1 }
            : item
        );
      }

      if (product.stock < 1) {
        setMessage("Product is out of stock.");
        return current;
      }

      return [...current, { ...product, quantity: 1 }];
    });
  };

  const placeOrder = async () => {
    if (cart.length === 0) {
      setMessage("Your cart is empty.");
      return;
    }

    setLoading(true);

    try {
      const createdOrders = [];

      for (const item of cart) {
        const response = await axios.post(`${ORDER_API}/orders`, {
          id: Date.now() + createdOrders.length,
          product_id: item.id,
          quantity: item.quantity,
        });

        createdOrders.push(response.data.order);
      }

      setOrders((current) => [...createdOrders, ...current]);
      setCart([]);
      setMessage("Order placed successfully!");
    } catch (error) {
      setMessage(
        error.response?.data?.detail || "Unable to place order."
      );
    } finally {
      setLoading(false);
    }
  };

  const total = cart.reduce(
    (sum, item) => sum + item.price * item.quantity,
    0
  );

  return (
    <div className="app">
      <header className="navbar">
        <h2>HEMA STORE</h2>
        <div>🛒 Cart ({cart.length})</div>
      </header>

      <main className="container">
        <section className="hero">
          <h1>Welcome to Hema Store</h1>
          <p>Explore products and place your orders.</p>
        </section>

        <section className="admin-section">
          <h2>Add New Product</h2>

          <form className="product-form" onSubmit={addProduct}>
            <input
              type="number"
              placeholder="Product ID"
              value={form.id}
              onChange={(e) =>
                setForm({ ...form, id: e.target.value })
              }
              required
            />

            <input
              placeholder="Product Name"
              value={form.name}
              onChange={(e) =>
                setForm({ ...form, name: e.target.value })
              }
              required
            />

            <input
              type="number"
              placeholder="Price"
              value={form.price}
              onChange={(e) =>
                setForm({ ...form, price: e.target.value })
              }
              required
              min="0"
            />

            <input
              type="number"
              placeholder="Stock"
              value={form.stock}
              onChange={(e) =>
                setForm({ ...form, stock: e.target.value })
              }
              required
              min="0"
            />

            <button type="submit">Add Product</button>
          </form>
        </section>

        {message && <p className="message">{message}</p>}

        <section>
          <h2>Our Products</h2>

          <div className="products">
            {products.map((product) => (
              <div className="product-card" key={product.id}>
                <div className="product-icon">📦</div>
                <h3>{product.name}</h3>
                <p>₹{product.price.toLocaleString("en-IN")}</p>
                <small>Available stock: {product.stock}</small>

                <button
                  disabled={product.stock < 1}
                  onClick={() => addToCart(product)}
                >
                  {product.stock < 1 ? "Out of stock" : "Add to Cart"}
                </button>
              </div>
            ))}
          </div>

          {products.length === 0 && (
            <p>No products available. Add your first product above.</p>
          )}
        </section>

        <section className="cart-section">
          <h2>Shopping Cart</h2>

          {cart.map((item) => (
            <div className="cart-item" key={item.id}>
              <span>{item.name} × {item.quantity}</span>
              <strong>₹{item.price * item.quantity}</strong>
            </div>
          ))}

          <h3>Total: ₹{total.toLocaleString("en-IN")}</h3>

          <button
            disabled={loading || cart.length === 0}
            onClick={placeOrder}
          >
            {loading ? "Placing Order..." : "Place Order"}
          </button>
        </section>

        <section className="orders-section">
          <h2>Recent Orders</h2>

          {orders.map((order) => (
            <div className="cart-item" key={order.id}>
              <span>
                #{order.id} – {order.product_name}
              </span>
              <strong>₹{order.total_price}</strong>
            </div>
          ))}

          {orders.length === 0 && <p>No new orders in this session.</p>}
        </section>
      </main>
    </div>
  );
}

export default App;
