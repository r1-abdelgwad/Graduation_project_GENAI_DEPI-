// filename: src/pages/ProductDetails.jsx
import React, { useState, useEffect } from "react";
import { useParams } from "react-router-dom";
import { useLang } from "../context/LangContext.jsx";

export default function ProductDetails() {
  const { id } = useParams();
  const { dict, lang } = useLang();

  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [activeImg, setActiveImg] = useState("");

  useEffect(() => {
    setLoading(true);
    // Fetch from backend
    fetch(`http://localhost:8000/products/${id}`)
      .then((res) => {
        if (!res.ok) throw new Error("Product not found");
        return res.json();
      })
      .then((data) => {
        // Map API response to UI format
        const mappedProduct = {
          id: data.laptop_id,
          name: data.name,
          mainImg: data.image_path,
          gallery: [data.image_path], // Use same image for gallery since we only have one
          specs: [
            { key: "cpu", labelAr: "المعالج", labelEn: "Processor", value: data.cpu },
            { key: "gpu", labelAr: "الرسومات", labelEn: "Graphics", value: data.gpu },
            { key: "ram", labelAr: "الذاكرة", labelEn: "RAM", value: data.ram },
            { key: "storage", labelAr: "التخزين", labelEn: "Storage", value: data.storage },
            { key: "display", labelAr: "الشاشة", labelEn: "Display", value: data.display_size },
            { key: "brand", labelAr: "الماركة", labelEn: "Brand", value: data.brand },
          ],
          descAr: `استمتع بأداء قوي مع لابتوب ${data.brand} ${data.name}. مثالي للاستخدام اليومي والمهام المتعددة.`,
          descEn: `Experience powerful performance with the ${data.brand} ${data.name}. Perfect for daily use and multitasking.`,
          priceEGP: data.price,
        };

        setProduct(mappedProduct);
        setActiveImg(mappedProduct.mainImg);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError(true);
        setLoading(false);
      });
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-[60vh] flex items-center justify-center">
        <div className="w-8 h-8 border-4 border-gray-300 border-t-black rounded-full animate-spin"></div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="min-h-[60vh] flex flex-col items-center justify-center">
        <h2 className="text-2xl font-bold">
          {lang === "ar" ? "المنتج غير موجود" : "Product not found"}
        </h2>
      </div>
    );
  }

  const specsTitle = lang === "ar" ? "المواصفات" : "Specifications";
  const aboutTitle = lang === "ar" ? "عن الجهاز" : "About this Laptop";

  return (
    <div className="max-w-7xl mx-auto px-4 py-20">
      <div className="grid md:grid-cols-12 gap-10 items-start">
        {/* الصور */}
        <div className="md:col-span-6 space-y-3">
          <img
            src={activeImg}
            alt={product.name}
            className="rounded-xl shadow img-lift w-full object-cover"
          />
          <div className="flex gap-2">
            {product.gallery.map((g, i) => {
              const isActive = g === activeImg;
              return (
                <button
                  key={i}
                  type="button"
                  onClick={() => setActiveImg(g)}
                  className={`border rounded-lg p-[2px] bg-white transition ${isActive ? "border-black" : "border-gray-200 hover:border-gray-400"
                    }`}
                >
                  <img
                    src={g}
                    alt=""
                    className="w-20 h-20 object-cover rounded-md"
                  />
                </button>
              );
            })}
          </div>
        </div>

        {/* التفاصيل */}
        <div className="md:col-span-6 space-y-3">
          <h1 className="text-3xl font-bold">{product.name}</h1>
          <p className="text-xl font-semibold">
            {dict.priceEGP(product.priceEGP)}
          </p>

          {/* جدول المواصفات */}
          <h3 className="text-lg font-bold mt-6 mb-2">{specsTitle}</h3>
          <table className="w-full border text-sm">
            <tbody>
              {product.specs.map((row) => (
                <tr key={row.key} className="border-b">
                  <td className="p-2 w-40 font-medium bg-gray-50">
                    {lang === "ar" ? row.labelAr : row.labelEn}
                  </td>
                  <td className="p-2">{row.value}</td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* الوصف */}
          <div className="mt-6">
            <h3 className="text-lg font-bold mb-2">{aboutTitle}</h3>
            <p className="text-gray-700 text-sm leading-relaxed">
              {lang === "ar" ? product.descAr : product.descEn}
            </p>
          </div>

          {/* الأزرار */}
          <div className="mt-6 flex flex-col sm:flex-row gap-3">
            <button className="nx-btn nx-btn-dark flex-1">
              {lang === "ar" ? "أضف إلى السلة" : "Add to Cart"}
            </button>
            <button className="nx-btn flex-1 border">
              {lang === "ar" ? "اسأل عن المنتج" : "Ask for recommendation"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
