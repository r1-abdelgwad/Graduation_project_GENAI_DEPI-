/* filename: src/pages/Home.jsx */
/* ─────────────────────────────────────────────────────────────
   🏠 Home Page – Nexon Laptops (AR/EN + EGP)
   ──────────────────────────────────────────────────────────── */

import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useLang } from "../context/LangContext.jsx";

// صور من مجلد public/images
const heroImg = "/images/1.png";
const imgs = [1, 2, 3, 4, 5, 6, 7].map((i) => `/images/${i}.png`);

export default function Home() {
  const { dict, lang } = useLang();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("http://localhost:8000/products")
      .then((res) => res.json())
      .then((data) => {
        // Map API data to UI format
        const mapped = data.map((p) => ({
          id: p.laptop_id, // Use DB ID (integer)
          name: p.name,
          img: p.image_path || imgs[0],
          descAr: `لابتوب ${p.brand} بمعالج ${p.cpu} وذاكرة ${p.ram}.`,
          descEn: `${p.brand} laptop with ${p.cpu} and ${p.ram}.`,
          priceEGP: p.price,
        }));
        setProducts(mapped);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to fetch products", err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="pt-16">

      {/* ───────── Hero ───────── */}
      <section id="hero" className="py-14">
        <div className="max-w-7xl mx-auto px-4 grid gap-10 md:grid-cols-12 items-center">
          <div className="md:col-span-7 space-y-4 order-1">
            <h1 className="text-4xl md:text-5xl font-bold leading-tight">
              {dict.heroTitle}
            </h1>
            <p className="text-[15px] md:text-base text-gray-600">
              {dict.heroSub}
            </p>
            <div className="pt-2">
              <a href="#featured" className="nx-btn nx-btn-dark">
                {dict.cta}
              </a>
            </div>
          </div>

          <div className="md:col-span-5 order-2">
            <div className="card overflow-hidden">
              <img
                src={heroImg}
                alt="Nexon hero"
                className="w-full h-full object-cover img-lift"
              />
            </div>
          </div>
        </div>
      </section>

      {/* ───────── Categories ───────── */}
      <section id="categories" className="py-14">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="text-2xl md:text-3xl font-bold mb-6">
            {dict.catTitle}
          </h2>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {dict.cats.map((c) => (
              <button
                key={c}
                className="w-full border rounded-xl py-3 text-sm hover:bg-gray-50 transition"
              >
                {c}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* ───────── Featured Products ───────── */}
      <section id="featured" className="py-14">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="text-2xl md:text-3xl font-bold mb-8">
            {dict.featured}
          </h2>

          {loading ? (
            <div className="text-center py-10">Loading products...</div>
          ) : (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {products.map((p) => (
                <article
                  key={p.id}
                  className="card overflow-hidden hover:shadow-xl transition duration-300"
                >
                  <div className="aspect-[4/3] overflow-hidden">
                    <img
                      src={p.img}
                      alt={p.name}
                      className="w-full h-full object-cover img-lift"
                    />
                  </div>

                  <div className="p-4 space-y-2">
                    <h3 className="font-semibold">{p.name}</h3>
                    <p className="text-sm text-gray-600">
                      {lang === "ar" ? p.descAr : p.descEn}
                    </p>

                    <div className="flex items-center justify-between pt-2">
                      <span className="font-bold">{dict.priceEGP(p.priceEGP)}</span>
                      <Link
                        to={`/product/${p.id}`}
                        className="nx-btn nx-btn-dark"
                      >
                        {dict.details}
                      </Link>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* ───────── About Section ───────── */}
      <section id="about" className="py-16 section-soft">
        <div className="max-w-7xl mx-auto px-4 grid gap-8 md:grid-cols-12 items-center">
          <div className="md:col-span-5">
            <div className="card overflow-hidden">
              <img
                src={imgs[3]}
                alt="About Nexon"
                className="w-full h-full object-cover"
              />
            </div>
          </div>

          <div className="md:col-span-7 space-y-3">
            <h3 className="text-2xl md:text-3xl font-bold">
              {dict.aboutTitle}
            </h3>
            <p className="text-[15px] md:text-base text-gray-700">
              {dict.aboutText}
            </p>
          </div>
        </div>
      </section>

      {/* ───────── Contact Section ───────── */}
      <section id="contact" className="py-16">
        <div className="max-w-3xl mx-auto px-4">
          <h3 className="text-2xl md:text-3xl font-bold mb-6 text-center">
            {dict.contact}
          </h3>

          <form className="card p-6 grid gap-4">
            <input className="input" placeholder={dict.name} />
            <input type="email" className="input" placeholder={dict.email} />
            <textarea className="input min-h-32" placeholder={dict.message} />

            <div className="text-center">
              <button type="button" className="nx-btn nx-btn-dark px-6">
                {dict.send}
              </button>
            </div>
          </form>
        </div>
      </section>

    </div>
  );
}
