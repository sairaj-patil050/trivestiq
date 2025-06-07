// In src/app/news/page.tsx
"use client";

import { useState, useEffect } from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Loader2, AlertCircle, Newspaper } from 'lucide-react';

// Define the structure of a news article
interface Article {
  title: string;
  description: string;
  url: string;
  image: string;
  publishedAt: string;
  source: {
    name: string;
    url: string;
  };
}

const NewsCard = ({ article }: { article: Article }) => {
  const timeAgo = (date: string) => {
    const seconds = Math.floor((new Date().getTime() - new Date(date).getTime()) / 1000);
    let interval = seconds / 31536000;
    if (interval > 1) return Math.floor(interval) + " years ago";
    interval = seconds / 2592000;
    if (interval > 1) return Math.floor(interval) + " months ago";
    interval = seconds / 86400;
    if (interval > 1) return Math.floor(interval) + " days ago";
    interval = seconds / 3600;
    if (interval > 1) return Math.floor(interval) + " hours ago";
    interval = seconds / 60;
    if (interval > 1) return Math.floor(interval) + " minutes ago";
    return Math.floor(seconds) + " seconds ago";
  };

  return (
    <Card className="bg-gray-800/50 border-gray-700 hover:bg-gray-700/50 transition-colors duration-200 overflow-hidden">
      <CardContent className="p-0 md:p-6 md:flex md:items-start md:gap-6">
        <div className="md:w-1/3 h-48 md:h-full">
          <img
            src={article.image || '/placeholder-image.jpg'}
            alt={article.title}
            className="w-full h-full object-cover rounded-t-lg md:rounded-l-lg md:rounded-t-none"
            onError={(e) => {
              e.currentTarget.onerror = null;
              e.currentTarget.src = '/placeholder-image.jpg';
            }}
          />
        </div>
        <div className="md:w-2/3 p-6 md:p-0">
          <p className="text-sm text-gray-400 mb-2">
            {article.source.name} • {timeAgo(article.publishedAt)}
          </p>
          <h3 className="text-xl font-bold text-white mb-3">
            <a 
              href={article.url} 
              target="_blank" 
              rel="noopener noreferrer" 
              className="hover:text-blue-400"
            >
              {article.title}
            </a>
          </h3>
          <p className="text-gray-300 mb-4">{article.description}</p>
          <a 
            href={article.url} 
            target="_blank" 
            rel="noopener noreferrer" 
            className="text-blue-400 font-semibold hover:underline"
          >
            Read More →
          </a>
        </div>
      </CardContent>
    </Card>
  );
};

export default function NewsPage() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchNews = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/news/');
        
        if (!response.ok) {
          throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const data = await response.json();
        
        // Validate response structure
        if (data.success && Array.isArray(data.articles)) {
          setArticles(data.articles);
        } else {
          throw new Error(data.error || 'Invalid response structure');
        }
      } catch (err: any) {
        setError(err.message || 'Failed to fetch news');
      } finally {
        setIsLoading(false);
      }
    };
    
    fetchNews();
  }, []);

  return (
    <>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center">
          <Newspaper className="mr-3 h-8 w-8 text-blue-500" />
          Financial News
        </h1>
        <p className="text-gray-400">Latest business and market updates from India</p>
      </div>

      {isLoading && (
        <div className="flex justify-center items-center py-20">
          <Loader2 className="h-12 w-12 animate-spin text-blue-500" />
        </div>
      )}

      {error && (
        <div className="bg-red-900/20 border border-red-700 text-red-300 p-4 rounded-lg flex items-center">
          <AlertCircle className="h-5 w-5 mr-3" /> 
          <div>
            <p className="font-bold">Error loading news</p>
            <p className="text-sm">{error}</p>
          </div>
        </div>
      )}

      {/* Fixed rendering with proper array checks */}
      {!isLoading && !error && (
        <div className="space-y-6">
          {articles.length > 0 ? (
            articles.map((article, index) => (
              <NewsCard key={`${article.title}-${index}`} article={article} />
            ))
          ) : (
            <div className="text-center py-12 text-gray-400">
              <Newspaper className="mx-auto h-12 w-12 mb-4" />
              <p>No news articles available at this time</p>
              <p className="text-sm mt-2">Please try again later</p>
            </div>
          )}
        </div>
      )}
    </>
  );
}